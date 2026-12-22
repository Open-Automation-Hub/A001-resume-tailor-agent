"""Close Claude's finished tabs (submitted applications/forms). Never touches the user's other tabs."""
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://localhost:9222")
    for pg in b.contexts[0].pages:
        t = pg.title()
        if t.startswith("You have submitted") or ("forms." in pg.url and "Your response was submitted" in pg.inner_text("body")[:200]):
            pg.close()
    print("tabs:", [x.title()[:45] for x in b.contexts[0].pages])
