"""Real Chromium E2E against a real Streamlit process, including custom v2 JS."""
from io import BytesIO
import base64
import os
from pathlib import Path
import re
import socket
import subprocess
import sys
import time
from urllib.request import urlopen

from PIL import Image, ImageChops, ImageDraw
from playwright.sync_api import expect, sync_playwright
import pytest

from src.image_io import document_input
from src.runtime import runtime_info

ROOT = Path(__file__).resolve().parents[2]
pytestmark = pytest.mark.browser


@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        yield browser
        browser.close()


@pytest.fixture(scope="module")
def servers(tmp_path_factory):
    processes = []
    logs = []
    addresses = {}
    for mode in ("demo", "local", "noocr"):
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            port = listener.getsockname()[1]
        log = (tmp_path_factory.mktemp(mode) / "server.log").open("w", encoding="utf-8")
        env = {**os.environ, "DOCGUARD_MODE": "demo" if mode == "noocr" else mode, "PYTHONUTF8": "1"}
        if mode == "noocr":
            env["DOCGUARD_TESSERACT_CMD"] = str(ROOT / ".tools/nonexistent-tesseract.exe")
        process = subprocess.Popen([sys.executable, "-m", "streamlit", "run", "app.py",
                                    "--server.address", "127.0.0.1", "--server.port", str(port)],
                                   cwd=ROOT, env=env, stdout=log, stderr=log,
                                   creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
        processes.append(process)
        logs.append(log)
        address = f"http://127.0.0.1:{port}"
        for attempt in range(150):
            if process.poll() is not None:
                pytest.fail("Streamlit test server exited; inspect temporary server.log")
            try:
                with urlopen(address + "/_stcore/health", timeout=.5) as response:
                    if response.status == 200:
                        break
            except OSError:
                time.sleep(.2)
        else:
            pytest.fail("Streamlit test server did not become healthy")
        addresses[mode] = address
    yield addresses
    for process in processes:
        process.terminate()
        process.wait(timeout=10)
    for log in logs:
        log.close()


def choose_sample(page, sample_id):
    # Streamlit's selectbox list closes on any scroll of the page. Opening it from a
    # partly scrolled page makes the browser scroll the field fully into view right
    # after it opens, which closed the list again (CI flake). Open it from the top.
    page.get_by_test_id("stMain").evaluate(
        "async main => { main.scrollTo({top: 0, behavior: 'instant'});"
        " await new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))); }")
    selector = page.get_by_role("combobox", name="Sentetik örnek")
    expect(selector).to_be_in_viewport(ratio=1)
    selector.click()
    expect(page.get_by_role("listbox")).to_be_visible()
    page.get_by_role("option", name=re.compile(f"^{sample_id} ")).click()
    expect(selector).to_have_value(re.compile(f"^{sample_id} ·"))


def open_sample(page, address, index=0):
    page.goto(address)
    choose_sample(page, f"sample-{index+1:02d}")
    page.get_by_role("button", name="Örneği aç", exact=True).click()
    expect(page.locator("svg.canvas")).to_be_visible()
    expect(page.locator('.document-image')).to_have_attribute('href',re.compile(r'^data:image/png;base64,'))


def position(page, x, y):
    return page.locator("svg.canvas").evaluate("(el,p)=>{const q=new DOMPoint(p.x,p.y).matrixTransform(el.getScreenCTM());return {x:q.x,y:q.y};}", {"x":x,"y":y})


def drag(page, start, end):
    expect(page.locator('.studio')).to_have_attribute('aria-busy','false')
    page.locator("svg.canvas").scroll_into_view_if_needed()
    a, b = position(page, *start), position(page, *end)
    page.mouse.move(a["x"], a["y"])
    page.mouse.down()
    page.mouse.move(b["x"], b["y"], steps=8)
    page.mouse.up()
    expect(page.locator('.studio')).to_have_attribute('aria-busy','false')


def box_coordinates(page):
    return page.locator(".box.active").evaluate("el=>({x:+el.getAttribute('x'),y:+el.getAttribute('y'),w:+el.getAttribute('width'),h:+el.getAttribute('height')})")


def test_full_review_export_and_invalidation(browser, servers, tmp_path):
    runtime_info()  # This is real OCR E2E, never silently substituted.
    context = browser.new_context(viewport={"width":1440,"height":1100}, device_scale_factor=2)
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda error:errors.append(str(error)))
    page.goto(servers["demo"])
    expect(page.locator('input[type="file"]')).to_have_count(0)
    screenshots = tmp_path / "screenshots"
    screenshots.mkdir(parents=True, exist_ok=True)
    page.get_by_role("button", name="Örneği aç", exact=True).wait_for()
    # Offline/local app: no Streamlit developer toolbar (Deploy, Rerun).
    expect(page.locator('[data-testid="stToolbar"]')).to_be_attached()
    expect(page.locator('[data-testid="stAppDeployButton"]')).to_have_count(0)
    expect(page.get_by_role("button", name="Deploy")).to_have_count(0)
    page.screenshot(path=str(screenshots / "01-sample-selection.png"), full_page=True)
    open_sample(page, servers["demo"])
    source_data = page.locator('.document-image').get_attribute('href').split(',',1)[1]
    with Image.open(BytesIO(base64.b64decode(source_data))) as displayed:
        assert ImageChops.difference(displayed,document_input('demo',sample_id='sample-01')).getbbox() is None
    page.get_by_role("button", name="Analiz et", exact=True).click()
    expect(page.get_by_text(re.compile("Analiz tamamlandı: 4 aday"))).to_be_visible(timeout=45000)
    expect(page.locator(".box")).to_have_count(4)
    page.locator(".delete").click()
    expect(page.locator('.studio')).to_have_attribute('aria-busy','false')
    expect(page.locator(".box")).to_have_count(3)
    page.locator('button[data-tool="draw"]').click()
    drag(page, (70, 610), (270, 650))
    try:
        expect(page.locator(".box")).to_have_count(4)
    except AssertionError:
        (ROOT / "artifacts").mkdir(exist_ok=True)
        page.screenshot(path=str(ROOT / "artifacts/e2e-failure.png"),full_page=True)
        print("UI exception:",page.locator('[data-testid="stException"]').all_text_contents())
        print("UI status:",page.locator('.status').all_text_contents())
        print("UI buttons:",page.get_by_role('button').all_text_contents())
        raise
    expect(page.get_by_label("Kutu X", exact=True)).to_have_value("70")
    # The active review row stays readable (was white text on #edf7f8).
    active_label = page.locator(".field-row.active button")
    expect(active_label).to_have_attribute("aria-pressed", "true")
    expect(active_label).to_have_css("color", "rgb(23, 43, 69)")
    # Status keeps the analysis result; the caption carries the edited count.
    expect(page.get_by_text(re.compile(r"Analiz tamamlandı: 4 aday\. Alanlar sonradan düzenlendi"))).to_be_visible()
    expect(page.get_by_text(re.compile(r"· 4 alan ·"))).to_be_visible()
    page.locator('button[data-tool="select"]').click()
    drag(page, (170, 630), (210, 650))
    expect(page.get_by_label("Kutu X", exact=True)).to_have_value("110")
    b = box_coordinates(page)
    drag(page, (b["x"]+b["w"],b["y"]+b["h"]), (b["x"]+b["w"]+30,b["y"]+b["h"]+20))
    # Mouse screen coordinates are quantized; outward rounding may cover one extra pixel.
    resized = int(page.get_by_label("Kutu genişliği", exact=True).input_value())
    assert b["w"]+29 <= resized <= b["w"]+32
    page.get_by_label("Kutu X", exact=True).fill("120")
    page.locator(".apply").click()
    expect(page.locator('.studio')).to_have_attribute('aria-busy','false')
    expect(page.locator(".box.active")).to_have_attribute("x","120")
    # Rerun preserves edits; reanalysis replaces rather than duplicates candidates.
    page.screenshot(path=str(screenshots / "02-review-editor.png"), full_page=True)
    expect(page.get_by_role("button", name="Sansürlenmiş PNG oluştur", exact=True)).to_be_disabled()
    page.get_by_text("Tüm belgeyi gözden geçirdim; otomatik tespit alan kaçırabilir.", exact=True).click()
    expect(page.get_by_label("Tüm belgeyi gözden geçirdim; otomatik tespit alan kaçırabilir.",exact=True)).to_be_checked()
    page.get_by_role("button", name="Sansürlenmiş PNG oluştur", exact=True).click()
    download_button = page.get_by_role("button", name="PNG indir", exact=True)
    expect(download_button).to_be_visible()
    rectangles = page.locator(".box:not(.excluded)").evaluate_all("els=>els.map(e=>({x:+e.getAttribute('x'),y:+e.getAttribute('y'),w:+e.getAttribute('width'),h:+e.getAttribute('height')}))")
    with page.expect_download() as download_info:
        download_button.click()
    download = download_info.value
    assert download.suggested_filename == "docguard-redacted.png"
    path = tmp_path / download.suggested_filename
    download.save_as(path)
    with Image.open(path) as result:
        source = document_input("demo", sample_id="sample-01")
        assert result.mode == "RGB" and not result.info and result.size == source.size
        for box in rectangles:
            area = result.crop((box["x"],box["y"],box["x"]+box["w"],box["y"]+box["h"]))
            assert area.getextrema() == ((0,0),(0,0),(0,0))
        assert result.getpixel((0,0)) == source.getpixel((0,0))
        expected_image = source.copy()
        expected_draw = ImageDraw.Draw(expected_image)
        for box in rectangles:
            expected_draw.rectangle((box["x"],box["y"],box["x"]+box["w"]-1,box["y"]+box["h"]-1),fill=(0,0,0))
        assert ImageChops.difference(result,expected_image).getbbox() is None
    page.screenshot(path=str(screenshots / "03-before-after.png"), full_page=True)
    # Any later edit revokes review and removes download.
    page.locator(".add-numeric").click()
    expect(page.locator('.studio')).to_have_attribute('aria-busy','false')
    expect(download_button).to_have_count(0)
    expect(page.get_by_label("Tüm belgeyi gözden geçirdim; otomatik tespit alan kaçırabilir.", exact=True)).not_to_be_checked()
    # A new document starts with no boxes and no output.
    choose_sample(page, "sample-02")
    page.get_by_role("button", name="Örneği aç", exact=True).click()
    expect(page.locator(".box")).to_have_count(0)
    expect(download_button).to_have_count(0)
    page.get_by_role("button", name="Analiz et", exact=True).click()
    expect(page.locator('.box')).to_have_count(4,timeout=45000)
    page.get_by_role("button", name="Yeniden analiz et", exact=True).click()
    expect(page.get_by_text(re.compile("Analiz tamamlandı: 4 aday"))).to_be_visible(timeout=45000)
    expect(page.locator('.box')).to_have_count(4)
    sample_box = page.get_by_role("combobox", name="Sentetik örnek")
    expect(sample_box).to_have_value(re.compile("^sample-02 ·"))
    page.get_by_role("button", name="Temizle", exact=True).click()
    expect(page.locator("svg.canvas")).to_have_count(0)
    # The sample selector is remounted empty too, matching the cleared server state.
    expect(sample_box).to_have_value("")
    expect(page.get_by_role("button", name="Örneği aç", exact=True)).to_be_disabled()
    assert not errors
    context.close()


def test_responsive_zoom_and_local_upload(browser, servers):
    context = browser.new_context(viewport={"width":390,"height":844})
    page = context.new_page()
    open_sample(page, servers["demo"])
    page.locator('.zoom').select_option("150")
    page.locator('button[data-tool="draw"]').click()
    drag(page, (60, 100), (180, 140))
    expect(page.locator('.box')).to_have_count(1)
    expect(page.get_by_label("Kutu X", exact=True)).to_have_value("60")
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    page.goto(servers["local"])
    page.locator('input[type="file"]').set_input_files(str(ROOT / "data/sample/public/sample-01.png"))
    upload_chip = page.get_by_text("sample-01.png", exact=True)
    expect(upload_chip).to_be_visible()
    page.get_by_role("button", name="Yüklenen görüntüyü aç", exact=True).click()
    expect(page.locator('svg.canvas')).to_be_visible()
    page.locator('.add-numeric').click()
    expect(page.locator('.box')).to_have_count(1)
    page.get_by_role("button", name="Temizle", exact=True).click()
    expect(page.locator('svg.canvas')).to_have_count(0)
    # Temizle also empties the uploader in the browser, not just server state.
    expect(upload_chip).to_have_count(0)
    expect(page.get_by_role("button", name="Yüklenen görüntüyü aç", exact=True)).to_be_disabled()
    context.close()


def test_real_browser_ocr_failure_preserves_manual_review(browser, servers):
    context = browser.new_context(viewport={"width":1280,"height":1000})
    page = context.new_page()
    open_sample(page,servers["noocr"])
    page.get_by_role("button",name="Analiz et",exact=True).click()
    expect(page.get_by_text(re.compile("OCR ortamı çalıştırılamadı"))).to_be_visible(timeout=15000)
    page.locator('.add-numeric').click()
    expect(page.locator('.studio')).to_have_attribute('aria-busy','false')
    expect(page.locator('.box')).to_have_count(1)
    page.get_by_text("Tüm belgeyi gözden geçirdim; otomatik tespit alan kaçırabilir.",exact=True).click()
    page.get_by_role("button",name="Sansürlenmiş PNG oluştur",exact=True).click()
    expect(page.get_by_role("button",name="PNG indir",exact=True)).to_be_visible()
    context.close()
