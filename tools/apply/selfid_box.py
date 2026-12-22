import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from config import profile
P = profile()
import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://localhost:9222")
    pg = [x for x in b.contexts[0].pages if "/apply/" in x.url][-1]
    lab = pg.locator('#checkBoxSelectList\\.disabilityIdGroup label', has_text=P["eeo"]["disability_label_starts_with"]).first
    lab.scroll_into_view_if_needed(); bb = lab.bounding_box(); pg.mouse.click(bb["x"]+10, bb["y"]+bb["height"]/2); time.sleep(1)
    print(pg.evaluate("[...document.querySelectorAll('[data-automation-id=checkbox]')].map(c=>c.getAttribute('data-automationcheckboxchecked')+':'+c.innerText.slice(0,30))"))
