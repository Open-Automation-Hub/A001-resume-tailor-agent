import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from config import profile
P = profile()
import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://localhost:9222")
    pg = [x for x in b.contexts[0].pages if "/apply/" in x.url][-1]
    m = pg.locator('[data-automation-id="dateSectionMonth-input"]').first
    m.scroll_into_view_if_needed(); bb = m.bounding_box(); pg.mouse.click(bb["x"]+bb["width"]/2, bb["y"]+bb["height"]/2); time.sleep(0.6)
    mm, dd, yyyy = P["expected_graduation"].split("/")
    pg.keyboard.type(mm, delay=80); pg.keyboard.type(dd, delay=80); pg.keyboard.type(yyyy, delay=80); pg.keyboard.press("Tab"); time.sleep(1)
    t = pg.inner_text("body"); i = t.find("Expected Graduation"); print(t[i:i+60].replace("\n", " | "))
