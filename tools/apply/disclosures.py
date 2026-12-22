import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from config import profile
P = profile()
import time
from playwright.sync_api import sync_playwright
def mc(pg, loc):
    loc.scroll_into_view_if_needed(); bb = loc.bounding_box(); pg.mouse.click(bb["x"]+min(12, bb["width"]/2), bb["y"]+bb["height"]/2); time.sleep(0.8)
def dd(pg, label, val):
    mc(pg, pg.locator('li', has=pg.locator('label', has_text=label)).last.locator('[data-automation-id="selectWidget"]').first)
    opts = pg.locator('[role="option"]'); texts = [t.strip() for t in opts.all_inner_texts()]
    if val not in texts: raise SystemExit(f"option {val!r} not in {texts}: fix profile eeo")
    mc(pg, opts.nth(texts.index(val)))
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://localhost:9222")
    pg = [x for x in b.contexts[0].pages if "/apply/" in x.url][-1]
    E = P["eeo"]
    dd(pg, "select your gender", E["gender"])
    for r in pg.locator('label').all():
        tx = r.inner_text().strip()
        if tx == E["hispanic_or_latino"] or tx.startswith(E["ethnicity_starts_with"]) or tx.startswith("I consent"):
            inp = pg.locator(f'input[id="{r.get_attribute("for")}"]')
            if not inp.is_checked(): mc(pg, r)
    dd(pg, "veteran status", E["veteran"])
    print(pg.evaluate("[...document.querySelectorAll('input:checked')].map(i=>i.labels[0].innerText.slice(0,40))"))
    t = pg.inner_text("body")
    for k in ("select your gender.", "veteran status."): i = t.find(k); print(t[i:i+60].replace("\n", " | "))
