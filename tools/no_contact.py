"""Does a posting forbid contacting the hiring team? Usage: no_contact.py R123456
Prints "NO_CONTACT: <phrase>" (then make NO follow-up draft; put extra proof in the Workday upload) or "OK"."""
import re, sys
from config import JDS
PAT = re.compile(r"refrain from (emailing|contacting|calling)|(please )?do not (email|contact|call)|don'?t (email|contact|call)"
                 r"|no (phone calls|calls|emails)|not to (email|contact)|without contacting", re.I)
t = (JDS / f"{sys.argv[1]}.md").read_text()
m = PAT.search(t)
print(f"NO_CONTACT: {t[max(0, m.start()-40):m.end()+60].strip()}" if m else "OK")
