import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from config import profile
P = profile()
import time, datetime
from playwright.sync_api import sync_playwright
def mc(pg, loc):
    loc.scroll_into_view_if_needed(); bb = loc.bounding_box(); pg.mouse.click(bb["x"]+bb["width"]/2, bb["y"]+bb["height"]/2); time.sleep(0.8)
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://localhost:9222")
    pg = [x for x in b.contexts[0].pages if "/apply/" in x.url][-1]
    name = pg.locator('li', has=pg.locator('label', has_text="Name")).first.locator("input").first
    name.fill(P["name"])
    mc(pg, pg.locator('[data-automation-id="dateSectionMonth-input"]').first); pg.keyboard.type(datetime.date.today().strftime("%m%d%Y")); time.sleep(0.5)
    for c in pg.locator('input[type=checkbox]').all():
        if c.evaluate("e=>e.labels&&e.labels[0]?e.labels[0].innerText:''").startswith(P["eeo"]["disability_label_starts_with"]):
            if not c.is_checked(): mc(pg, c)
    print(pg.evaluate("[...document.querySelectorAll('input:checked')].map(i=>i.labels[0].innerText.slice(0,60))"))
    print("name:", name.input_value())
    t = pg.inner_text("body"); i = t.find("Date\ncurrent"); print(t[i:i+40].replace("\n"," | "))
