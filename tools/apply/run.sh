#!/bin/zsh
# Fill one Workday student application up to Review. Usage: tools/apply/run.sh R123456 [--extra]
# --extra also uploads every PDF in profile/attachments/ (certificates etc.), for postings that want all proof in Workday
# Never submits. Submit only after the user's button approval: .venv/bin/python tools/apply/submit.py "<Job Title>"
set -u
cd "$(dirname "$0")/../.."
R=$1; PY=.venv/bin/python; A=tools/apply
N=$($PY -c "import json;print(json.load(open('data/specs/$R.json'))['name'])")
W() { $PY tools/wd.py "$@"; }
NEXT() { W mclick 'button[data-automation-id="wd-CommandButton_next"]' >/dev/null 2>&1; sleep 7; echo "→ $(W url | cut -d'|' -f2 | sed 's/ - Workday//')"; }
$PY $A/cleanup.py; $PY $A/open.py $R >/dev/null 2>&1; echo "→ $(W url | cut -d'|' -f2 | sed 's/ - Workday//')"
EXTRA=(); [[ "${2:-}" == "--extra" ]] && EXTRA=("$PWD"/profile/attachments/*.pdf(N))
W upload 'input[type="file"]' "$PWD/resumes/PDF/$N.pdf" "${EXTRA[@]}" | tail -1; sleep 6; NEXT
$PY tools/fill_experience.py data/specs/$R.json 2>&1 | grep -E "^errors|^work|^edu" | tr '\n' ';'; echo; NEXT
$PY $A/questions.py >/dev/null 2>&1; $PY $A/date.py 2>&1 | tail -1 | cut -c1-60; NEXT
$PY $A/disclosures.py 2>&1 | tail -3 | cut -c1-60; $PY $A/consent.py 2>&1 | tail -1; NEXT
$PY $A/selfid.py >/dev/null 2>&1; $PY $A/selfid_box.py 2>&1 | tail -1 | cut -c1-80; NEXT
W text 2>&1 | grep -E "BackSubmit|_Resume_" | head -2
