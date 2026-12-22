import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from config import profile
P = profile()
import time
from playwright.sync_api import sync_playwright
def mc(pg, loc):
    loc.scroll_into_view_if_needed(); bb = loc.bounding_box(); pg.mouse.click(bb["x"]+bb["width"]/2, bb["y"]+bb["height"]/2); time.sleep(0.8)
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://localhost:9222")
    pg = [x for x in b.contexts[0].pages if "/apply/" in x.url][-1]
    fs = lambda l: pg.locator('[data-automation-id="fieldSetBody"]').filter(has_text=l).last
    fs(P.get("student_id_label", "Student ID")).locator("textarea").fill(P["student_id"])
    fs("Program/Degree").locator("textarea").fill(P["program"])
    mc(pg, fs("Expected Graduation").locator('[data-automation-id="dateSectionMonth-input"]')); pg.keyboard.type(P["expected_graduation"].replace("/", ""))
    for label, val in {"Campus Location": P["campus"], "Work Study": P["work_study"], "postsecondary": P["worked_at_postsecondary"]}.items():
        mc(pg, fs(label).locator('[data-automation-id="decorationWrapper"]').first)
        opts = pg.locator('[role="option"]'); texts = [t.strip() for t in opts.all_inner_texts()]
        mc(pg, opts.nth(texts.index(val)))
    t = pg.inner_text("body"); i = t.find("Campus Location:"); print(t[i:i+330].replace("\n", " | "))
    print(pg.evaluate("[...document.querySelectorAll('textarea')].map(t=>t.value)"))
