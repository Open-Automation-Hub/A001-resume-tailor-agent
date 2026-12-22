#!/bin/zsh
# One-time setup. Safe to run again.
set -e
cd "$(dirname "$0")"
command -v python3 >/dev/null || { echo "Install Python 3 first (https://www.python.org/downloads/)"; exit 1; }
[ -d "/Applications/Google Chrome.app" ] || echo "Note: install Google Chrome; the scripts use it."
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -q --upgrade pip
# --only-binary avoids compiling OpenCV from source (pdf2docx dependency), which can take an hour
.venv/bin/pip install -q --only-binary=:all: -r requirements.txt
if [ ! -d profile ]; then cp -R profile.example profile; echo "Created profile/ from the templates. Fill it in (or run /setting-up-profile in Claude Code)."; fi
mkdir -p data resumes/PDF resumes/DOCX resumes/ATTACHMENTS
[ -f data/widget_actions.json ] || echo '[]' > data/widget_actions.json
[ -f data/followups.json ] || echo '[]' > data/followups.json
.venv/bin/python tools/tracker.py init
echo "Setup done."
