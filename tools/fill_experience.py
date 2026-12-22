"""Fill Workday's "My Experience" step from profile/workday_profile.json + the job's resume spec.

Usage: fill_experience.py <spec.json>
Fixes Workday's resume parsing: exactly 3 work entries, correct titles/dates, role descriptions
from the tailored resume bullets; education field of study + years. Prints a compact check.
"""
import json
import pathlib
import sys

from playwright.sync_api import sync_playwright

from config import CDP, load

PROFILE = load("workday_profile.json")
SPEC = json.loads(pathlib.Path(sys.argv[1]).read_text())
EXP = next(s for s in SPEC["sections"] if s["heading"] == "EXPERIENCE")["entries"]


def fieldset(pg, legend):
    return pg.locator('[data-automation-id="fieldSetBody"]').filter(
        has=pg.locator('[data-automation-id="fieldSetLegendLabel"]', has_text=legend)).last  # innermost match


def set_text(panel, label, value):
    el = panel.get_by_label(label, exact=True).first
    el.click()
    el.fill(value)
    el.press("Tab")


def set_date(panel, group_label, idx, mm, yyyy):
    months = panel.locator('[data-automation-id="dateSectionMonth-input"]')
    years = panel.locator('[data-automation-id="dateSectionYear-input"]')
    if mm:
        months.nth(idx).click(); months.nth(idx).press("Meta+a"); months.nth(idx).type(mm)
    years.nth(idx).click(); years.nth(idx).press("Meta+a"); years.nth(idx).type(yyyy)


def main():
    with sync_playwright() as p:
        b = p.chromium.connect_over_cdp(CDP)
        pg = [x for c in b.contexts for x in c.pages if "/apply/" in x.url or "myworkday" in x.url][-1]  # newest application tab
        pg.set_default_timeout(15000)

        work = fieldset(pg, "Work Experience")
        panels = work.locator('[data-automation-id="panel"]')
        while panels.count() < len(PROFILE["work"]):
            work.locator('[data-automation-id="panelSetAddButton"]').last.click()
            pg.wait_for_timeout(1500)
        while panels.count() > len(PROFILE["work"]):
            panels.last.locator('[data-automation-id="panelSetRowDeleteButton"]').click()
            pg.wait_for_timeout(1000)
        for i, w in enumerate(PROFILE["work"]):
            pn = panels.nth(i)
            set_text(pn, "Job Title", w["title"])
            set_text(pn, "Company", w["company"])
            set_text(pn, "Location", w["location"])
            cb = pn.get_by_label("I currently work here").first
            if cb.is_checked() != w["current"]:
                cb.click(force=True); pg.wait_for_timeout(800)  # icon svg overlays the box
            set_date(pn, "From", 0, *w["from"])
            if not w["current"]:
                set_date(pn, "To", 1, *w["to"])
            desc = "\n".join("• " + x for x in EXP[w["spec_index"]]["bullets"])
            ta = pn.locator('[data-automation-id="textAreaField"] textarea, textarea[data-automation-id="textAreaField"]').first
            ta.click(); ta.fill(desc); ta.press("Tab")
            print("work", i + 1, "ok:", w["title"])

        edu = fieldset(pg, "Education")
        epanels = edu.locator('[data-automation-id="panel"]')
        for i, e in enumerate(PROFILE["education"]):
            pn = epanels.nth(i)
            set_text(pn, "School or University", e["school"])
            if e["gpa"]:
                set_text(pn, "Overall Result (GPA)", e["gpa"])
            fos = pn.locator('[data-automation-id="multiSelectContainer"]').nth(1)
            if e["field"] not in fos.inner_text():
                inp = fos.locator("input").first
                inp.click(); inp.type(e["field"]); inp.press("Enter")
                pg.wait_for_timeout(2500)
                opt = pg.locator('[data-automation-id="promptOption"]', has_text=e["field"]).first
                if opt.count():
                    opt.click(); pg.wait_for_timeout(1000)
                else:
                    pg.keyboard.press("Escape")
                    print("  field of study not in list:", e["field"])
            yrs = pn.locator('[data-automation-id="dateSectionYear-input"]')
            if e.get("from") and yrs.count() >= 2:
                yrs.nth(0).click(); pg.keyboard.press("Meta+A"); yrs.nth(0).type(e["from"])
            yrs.nth(yrs.count() - 1).click(); pg.keyboard.press("Meta+A"); yrs.nth(yrs.count() - 1).type(e["to"])
            print("edu", i + 1, "ok:", e["school"], "| field shown:", fos.inner_text().replace("\n", " ")[-40:])

        errs = pg.locator('[data-automation-id="errorMessage"], [role=alert]').all_inner_texts()
        print("errors:", [x.strip()[:120] for x in errs if x.strip()])


if __name__ == "__main__":
    main()
