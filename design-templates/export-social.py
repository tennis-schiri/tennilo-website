from pathlib import Path
from playwright.sync_api import sync_playwright
import shutil
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'exports'
OUT.mkdir(exist_ok=True)
capture=ROOT/'design-templates/clubdisplay-capture.jpg'
with sync_playwright() as p:
    browser=p.chromium.launch()
    demo=browser.new_page(viewport={'width':1920,'height':1080},device_scale_factor=1,locale='de-DE',timezone_id='Europe/Berlin')
    fallback=False
    try:
        demo.goto('https://clubdisplay.tennilo.de/',wait_until='domcontentloaded',timeout=30000)
        demo.locator('footer .version').wait_for(timeout=15000)
        demo.locator('.home-tiles-six .home-tile:nth-child(6)').wait_for(timeout=15000)
        demo.screenshot(path=str(capture),type='jpeg',quality=92,animations='disabled')
    except Exception as exc:
        print('Live demo capture unavailable; using existing product page preview:',exc)
        shutil.copyfile(ROOT/'design-preview/product-clubdisplay.jpg',capture)
        fallback=True
    demo.close()
    page=browser.new_page(viewport={'width':1200,'height':2000},device_scale_factor=1)
    page.goto((ROOT/'design-templates/social-production.html').as_uri())
    if fallback:
        page.locator('#display-caption').evaluate("(e)=>e.textContent='Einblick in die ClubDisplay-Produktseite.'")
    page.evaluate("Promise.all(Array.from(document.images, img => img.decode()))")
    for ident,size in [('clubdisplay',(1080,1350)),('score',(1080,1920)),('founders',(1080,1350))]:
        locator=page.locator('#'+ident)
        box=locator.bounding_box()
        assert (round(box['width']),round(box['height'])) == size
        assert locator.evaluate("(e)=>e.scrollHeight<=e.clientHeight+1 && e.scrollWidth<=e.clientWidth+1"), ident+' overflows'
        locator.screenshot(path=str(OUT/f'tennilo-{ident}-01.png'),animations='disabled')
    browser.close()
    (OUT/'export-info.txt').write_text('ClubDisplay: '+('existing product page preview' if fallback else 'public TENNILO demo screenshot')+'\nSCORE: concept / in development\nOriginal brand assets; review before scheduling.\n',encoding='utf-8')
