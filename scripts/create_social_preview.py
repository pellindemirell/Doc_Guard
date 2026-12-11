"""Compose a 1200x630 preview with an actual app screenshot, using local assets only."""
import base64
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def create():
    source = ROOT / "assets/screenshots/02-review-editor.png"
    screenshot = base64.b64encode(source.read_bytes()).decode("ascii")
    html = f"""<!doctype html><html lang="tr"><meta charset="utf-8"><style>
    *{{box-sizing:border-box}}body{{margin:0;width:1200px;height:630px;background:#f7f9fc;color:#172b45;font-family:Arial,sans-serif;overflow:hidden}}
    main{{display:grid;grid-template-columns:420px 1fr;gap:48px;padding:56px;height:630px}}
    .brand{{font-size:28px;font-weight:bold;color:#087f8c;letter-spacing:-1px}}
    h1{{font-size:52px;line-height:1.07;letter-spacing:-2px;margin:68px 0 24px}}
    p{{font-size:22px;line-height:1.5;color:#465b72;margin:0}}
    .tag{{display:inline-block;margin-top:28px;padding:10px 14px;background:#e0f1f2;color:#075d67;font-size:16px;border-radius:5px}}
    .screen{{margin-top:30px;height:490px;border:1px solid #bdcbd8;border-radius:12px;overflow:hidden;background:white;box-shadow:0 12px 36px #172b4514}}
    img{{width:100%;height:100%;object-fit:cover;object-position:center}}
    </style><main><section><div class="brand">DocGuard</div><h1>Privacy Beyond<br>the Surface</h1><p>Intelligent Sensitive Data<br>Redaction Studio</p><span class="tag">OCR · İnsan incelemesi · Temiz PNG</span></section><section class="screen"><img alt="Gerçek DocGuard inceleme stüdyosu; kurgusal belge" src="data:image/png;base64,{screenshot}"></section></main></html>"""
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width":1200,"height":630},device_scale_factor=1)
        page.set_content(html,wait_until="load")
        page.screenshot(path=str(ROOT / "assets/social-preview.png"))
        browser.close()
    print("Created assets/social-preview.png (1200x630), using actual synthetic-only app screenshot")


if __name__ == "__main__":
    create()
