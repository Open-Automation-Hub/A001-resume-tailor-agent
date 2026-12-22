"""Local live mirror of the Workday tab Claude is driving (view-only), for the app's Browser pane.

Serves http://localhost:8765 : a page that reloads a screenshot of the Workday tab every second.
"""
import base64
import http.server
import json

from playwright.sync_api import sync_playwright

PORT = 8765
PAGE = """<!doctype html><html><head><meta charset="utf-8"><title>Workday live view</title>
<style>body{margin:0;background:#111;color:#ccc;font:13px -apple-system,sans-serif}
#bar{padding:6px 10px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
img{width:100%;display:block}</style></head><body>
<div id="bar">Live view of the Workday tab Claude is controlling (view only)</div><img id="s">
<script>
async function tick(){try{const r=await fetch('/shot');const j=await r.json();
document.getElementById('s').src='data:image/jpeg;base64,'+j.img;
document.getElementById('bar').textContent='LIVE · '+j.title+' · '+j.url;}catch(e){}
setTimeout(tick,1000)}tick();
</script></body></html>""".encode()

pw = sync_playwright().start()
browser = pw.chromium.connect_over_cdp("http://127.0.0.1:9222")


def workday_page():
    pages = [p for c in browser.contexts for p in c.pages]
    return next((p for p in reversed(pages) if "myworkday" in p.url or "microsoftonline" in p.url), None)


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        if self.path.startswith("/shot"):
            pg = workday_page()
            if pg is None:
                body = json.dumps({"img": "", "title": "No Workday tab open", "url": ""}).encode()
            else:
                try:
                    cdp = pg.context.new_cdp_session(pg)
                    data = cdp.send("Page.captureScreenshot", {"format": "jpeg", "quality": 60})["data"]
                    cdp.detach()
                except Exception as e:  # tab busy/navigating
                    data = ""
                body = json.dumps({"img": data, "title": pg.title() if data else "loading…", "url": pg.url}).encode()
            ctype = "application/json"
        else:
            body, ctype = PAGE, "text/html"
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


print(f"live view on http://localhost:{PORT}", flush=True)
http.server.HTTPServer(("127.0.0.1", PORT), H).serve_forever()
