"""Run anonymous Chromium acceptance against a specified DocGuard deployment."""
import argparse
import base64
from datetime import datetime
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from PIL import Image, ImageChops, ImageDraw
from playwright.sync_api import expect, sync_playwright

ROOT=Path(__file__).resolve().parents[1]
def verify(url):
    output=ROOT/"artifacts/live-qa"
    output.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as p:
        browser=p.chromium.launch()
        context=browser.new_context(viewport={"width":1440,"height":1000},accept_downloads=True)
        assert context.cookies()==[]
        page=context.new_page()
        response=page.goto(url,wait_until="domcontentloaded")
        assert response is not None and response.ok and response.url.startswith("https://")
        frame=page.frame_locator('iframe[title="streamlitApp"]')
        expect(frame.get_by_text("Privacy Beyond the Surface",exact=True)).to_be_visible(timeout=120000)
        expect(frame.locator('.ds-wordmark')).to_contain_text('DocGuard')
        expect(frame.locator('.ds-wordmark')).to_contain_text('Intelligent Sensitive Data Redaction Studio')
        assert 'DocGuard' in page.title()
        assert frame.locator('input[type="file"]').count()==0
        page.screenshot(path=str(output/'01-anonymous-home.png'),full_page=True)
        frame.get_by_role('combobox',name='Sentetik örnek').click()
        frame.get_by_role('option',name='sample-01 · Müşteri formu · clean',exact=True).click()
        frame.get_by_role('button',name='Örneği aç',exact=True).click()
        expect(frame.locator('.document-image')).to_have_attribute('href',re.compile('^data:image'))
        source=Image.open(BytesIO(base64.b64decode(frame.locator('.document-image').get_attribute('href').split(',',1)[1]))).convert('RGB')
        frame.get_by_role('button',name='Analiz et',exact=True).click()
        expect(frame.locator('.box')).to_have_count(4,timeout=60000)
        expect(frame.get_by_role('button',name='Sansürlenmiş PNG oluştur',exact=True)).to_be_disabled()
        def drag(start,end):
            expect(frame.locator('.studio')).to_have_attribute('aria-busy','false')
            canvas=frame.locator('svg.canvas');canvas.scroll_into_view_if_needed()
            offset=page.locator('iframe[title="streamlitApp"]').bounding_box()
            def position(point):
                q=canvas.evaluate('(el,p)=>{const q=new DOMPoint(p.x,p.y).matrixTransform(el.getScreenCTM());return {x:q.x,y:q.y};}',dict(x=point[0],y=point[1]))
                return q['x']+offset['x'],q['y']+offset['y']
            a,b=position(start),position(end)
            page.mouse.move(*a);page.mouse.down();page.mouse.move(*b,steps=8);page.mouse.up()
            expect(frame.locator('.studio')).to_have_attribute('aria-busy','false')
        frame.locator('button[data-tool="draw"]').click()
        drag((70,610),(270,650));expect(frame.locator('.box')).to_have_count(5)
        frame.locator('button[data-tool="select"]').click()
        drag((170,630),(200,645))
        box=frame.locator('.box.active').evaluate("e=>({x:+e.getAttribute('x'),y:+e.getAttribute('y'),w:+e.getAttribute('width'),h:+e.getAttribute('height')})")
        drag((box['x']+box['w'],box['y']+box['h']),(box['x']+box['w']+25,box['y']+box['h']+15))
        frame.locator('.delete').click()
        expect(frame.locator('.studio')).to_have_attribute('aria-busy','false')
        expect(frame.locator('.box')).to_have_count(4)
        boxes=frame.locator('.box').evaluate_all("els=>els.map(e=>({x:+e.getAttribute('x'),y:+e.getAttribute('y'),w:+e.getAttribute('width'),h:+e.getAttribute('height')}))")
        frame.get_by_text('Tüm belgeyi gözden geçirdim; otomatik tespit alan kaçırabilir.',exact=True).click()
        frame.get_by_role('button',name='Sansürlenmiş PNG oluştur',exact=True).click()
        expect(frame.get_by_role('button',name='PNG indir',exact=True)).to_be_visible(timeout=30000)
        with page.expect_download() as pending:
            frame.get_by_role('button',name='PNG indir',exact=True).click()
        download=pending.value
        assert download.suggested_filename=='docguard-redacted.png'
        target=output/'docguard-redacted.png';download.save_as(str(target))
        actual=Image.open(target);assert actual.format=='PNG' and actual.mode=='RGB' and actual.info=={}
        expected=source.copy();draw=ImageDraw.Draw(expected)
        for b in boxes: draw.rectangle((b['x'],b['y'],b['x']+b['w']-1,b['y']+b['h']-1),fill='black')
        assert actual.size==expected.size and ImageChops.difference(actual,expected).getbbox() is None
        frame.get_by_text('Sonra · indirilecek gerçek PNG',exact=True).scroll_into_view_if_needed()
        page.screenshot(path=str(output/'02-permanent-png.png'),full_page=True)
        context.close()
        # A second context has no shared cookies/storage and tries a visitor-controlled query.
        second=browser.new_context();assert second.cookies()==[]
        parts = urlsplit(url)
        query = dict(parse_qsl(parts.query, keep_blank_values=True))
        query['DOCGUARD_MODE'] = 'local'
        independent = second.new_page()
        independent.goto(urlunsplit(parts._replace(query=urlencode(query))))
        second_frame=independent.frame_locator('iframe[title="streamlitApp"]')
        expect(second_frame.get_by_text('Demo · yalnız kurgu örnekler',exact=True)).to_be_visible(timeout=90000)
        assert second_frame.locator('input[type="file"]').count()==0
        second.close();browser.close()
    result=dict(url=url,date=datetime.now().isoformat(),status='PASS',anonymous_contexts=2,
                checks=['HTTPS strict certificate validation','DocGuard branding','synthetic selection',
                        'real OCR4 candidates (runtime requires tur+eng)','draw/move/resize/delete',
                        'approval gate','PNG download name','all output pixels','RGB/no metadata',
                        'no uploader','query cannot enable local mode'],
                local_checkout_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
                limitation='Checks the existing live UI; server revision/runtime are established separately from deployment logs. No second physical device used.')
    (output/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', required=True, help='HTTPS URL of the deployed DocGuard demo')
    args = parser.parse_args()
    address = urlsplit(args.url)
    if address.scheme != 'https' or not address.hostname:
        parser.error('--url must be an HTTPS address')
    verify(args.url)
