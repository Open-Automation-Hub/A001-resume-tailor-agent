"""Drive the logged-in Workday Chrome window (remote debugging on :9222).

Usage:
  wd.py url                      print current URL + title
  wd.py goto <url>
  wd.py text [maxchars]          visible page text
  wd.py shot <path>              screenshot
  wd.py click <selector>         Playwright selector (e.g. 'text=Find Jobs', '[data-automation-id=x]')
  wd.py fill <selector> <value>
  wd.py press <key>
  wd.py eval <js>                evaluate JS, print JSON result
  wd.py upload <selector> <file> [more files]
"""
import json
import sys

from playwright.sync_api import sync_playwright


def main():
    cmd, args = sys.argv[1], sys.argv[2:]
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        pages = [pg for ctx in browser.contexts for pg in ctx.pages]
        page = next((pg for pg in reversed(pages) if "myworkday" in pg.url), pages[-1])
        page.set_default_timeout(15000)
        if cmd == "url":
            print(page.url, "|", page.title())
        elif cmd == "goto":
            page.goto(args[0], wait_until="domcontentloaded")
            page.wait_for_timeout(4000)
            print(page.url, "|", page.title())
        elif cmd == "text":
            n = int(args[0]) if args else 8000
            print(page.inner_text("body")[:n])
        elif cmd == "shot":
            page.screenshot(path=args[0])
            print("saved", args[0])
        elif cmd == "click":
            page.locator(args[0]).first.click()
            page.wait_for_timeout(2500)
            print("clicked;", page.url)
        elif cmd == "mclick":  # real mouse click; Workday buttons ignore synthetic clicks
            el = page.locator(args[0]).first
            el.scroll_into_view_if_needed()
            box = el.bounding_box()
            page.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
            page.wait_for_timeout(int(args[1]) if len(args) > 1 else 6000)
            print("mclicked;", page.title())
        elif cmd == "form":  # compact view of the current application step
            print(page.title())
            print(json.dumps(page.evaluate("""() => [...document.querySelectorAll('[data-automation-id^="formField"], fieldset, [data-automation-id="richText"]')]
              .map(e => e.innerText.trim().replace(/\\s+/g,' ').slice(0,220)).filter(Boolean)"""), indent=0)[:6000])
        elif cmd == "fill":
            page.locator(args[0]).first.fill(args[1])
            print("filled")
        elif cmd == "press":
            page.keyboard.press(args[0])
            page.wait_for_timeout(2000)
            print("pressed")
        elif cmd == "eval":
            print(json.dumps(page.evaluate(args[0]), indent=1)[:12000])
        elif cmd == "upload":
            page.locator(args[0]).first.set_input_files(args[1:] if len(args) > 2 else args[1])
            page.wait_for_timeout(4000)
            print("uploaded")
        browser.close() if False else None  # never close the user's browser


if __name__ == "__main__":
    main()
