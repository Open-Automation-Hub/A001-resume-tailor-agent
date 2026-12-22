"""Quick health check for the widget's alert bar. Prints one JSON line.

{"chrome": true|false, "workday": "ok"|"signed_out"|"unknown", "checkedAt": ISO}
- chrome: the automation Chrome answers on port 9222
- workday: one background request with the browser's cookies (redirects not followed). No tab, no sign-in page,
  no Duo push. Never touches the user's tabs. Never types anything.
"""
import datetime as dt
import json
import urllib.request

from config import CDP, workday_home

out = {"chrome": False, "workday": "unknown",
       "checkedAt": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}
try:
    urllib.request.urlopen(CDP + "/json/version", timeout=3)
    out["chrome"] = True
except Exception:
    print(json.dumps(out))
    raise SystemExit(0)

from playwright.sync_api import sync_playwright  # noqa: E402

try:
    with sync_playwright() as p:
        ctx = p.chromium.connect_over_cdp(CDP).contexts[0]
        # Background request with the browser's cookies, redirects NOT followed:
        # no page opens, so no sign-in page and no Duo push.
        r = ctx.request.get(workday_home(), max_redirects=0, timeout=20000)
        loc = (r.headers.get("location") or "").lower()
        body = r.text() if r.status == 200 else ""
        # Signed out: a ~400-byte page whose script sends the browser to /authgwy/.../login.htmld
        if (r.status in (301, 302, 303, 307, 308) and any(s in loc for s in ("login", "microsoftonline", "okta", "saml", "authgwy"))) \
                or ("authgwy" in body and "login.htmld" in body):
            out["workday"] = "signed_out"
        elif r.status == 200:
            out["workday"] = "ok"
        out["status"] = r.status
except Exception as e:
    out["error"] = type(e).__name__
print(json.dumps(out))
