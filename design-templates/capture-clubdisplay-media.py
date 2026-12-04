"""Render genuine current ClubDisplay application offline, with its built-in demo data.
No live connections, credentials, club data, real bookings, or fabricated screenshots."""
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
DEMO=ROOT/'clubdisplay-media-source/public'
OUT=ROOT/'public/assets'
assert (DEMO/'index.html').is_file(), 'Demo source checkout missing'
with sync_playwright() as p:
    browser=p.chromium.launch()
    page=browser.new_page(viewport={'width':1920,'height':1080},device_scale_factor=1,locale='de-DE',timezone_id='Europe/Berlin')
    def route_handler(route):
        u=urlparse(route.request.url)
        if u.hostname!='clubdisplay.tennilo.de':
            return route.abort()
        if u.path.endswith('.php'):
            return route.fulfill(content_type='application/json',body='{"status":"unavailable","matches":[],"events":[],"posts":[]}')
        file=DEMO/('index.html' if u.path=='/' else u.path.lstrip('/'))
        if file.is_file() and file.resolve().is_relative_to(DEMO.resolve()):
            return route.fulfill(path=str(file))
        return route.abort()
    page.route('**/*',route_handler)
    page.goto('https://clubdisplay.tennilo.de/?edition=plus',wait_until='domcontentloaded',timeout=20000)
    page.locator('#nav button[data-action="home"]').wait_for(state='visible',timeout=20000)
    assert page.locator('html').get_attribute('data-demo-edition')=='plus'
    for name,selector in [('start','.home-tiles-six'),('courts','#screen [data-action]'),('teams','.fixture-card'),('news','.matchball-card')]:
        action='home' if name=='start' else name
        page.locator(f'#nav button[data-action="{action}"]').click(timeout=15000)
        page.locator(selector).first.wait_for(state='visible',timeout=20000)
        page.wait_for_timeout(450)
        page.screenshot(path=str(OUT/f'clubdisplay-demo-{name}.jpg'),type='jpeg',quality=93,animations='disabled')
        print('Captured from repository demo',name)
    browser.close()
