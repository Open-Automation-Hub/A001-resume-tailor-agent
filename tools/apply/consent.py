import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://localhost:9222")
    pg = [x for x in b.contexts[0].pages if "/apply/" in x.url][-1]
    cb = pg.locator('input[type=checkbox]').last
    print("last checkbox label:", cb.evaluate("e=>e.labels&&e.labels[0]?e.labels[0].innerText.slice(0,40):'(none)'"))
    if not cb.is_checked():
        cb.scroll_into_view_if_needed(); bb = cb.bounding_box(); pg.mouse.click(bb["x"]+bb["width"]/2, bb["y"]+bb["height"]/2); time.sleep(1)
    print("checked:", cb.is_checked())
