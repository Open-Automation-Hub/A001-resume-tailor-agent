import sys, time
from playwright.sync_api import sync_playwright
TITLE = sys.argv[1]  # exact job title in tab title, approved by the user
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://localhost:9222")
    tabs = [x for x in b.contexts[0].pages if "/apply/" in x.url and x.title().startswith(TITLE + " : Review")]
    assert len(tabs) == 1, [x.title() for x in b.contexts[0].pages]
    pg = tabs[0]; pg.bring_to_front()
    btn = pg.locator('button').filter(has_text="Submit").last
    btn.scroll_into_view_if_needed(); bb = btn.bounding_box(); pg.mouse.click(bb["x"]+bb["width"]/2, bb["y"]+bb["height"]/2)
    time.sleep(10)
    t = pg.inner_text("body"); print(pg.title()); print([l for l in t.split("\n") if l.strip()][:12])
