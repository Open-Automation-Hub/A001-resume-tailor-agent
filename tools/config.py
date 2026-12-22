"""Paths and the user's profile, in one place. Every script imports this instead of hard-coding personal data.

profile/profile.json is personal and gitignored. Copy profile.example/ to profile/ and fill it in
(the setting-up-profile skill does this with you).
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROFILE_DIR = ROOT / "profile"
DATA = ROOT / "data"
JDS = DATA / "jds"
SPECS = DATA / "specs"
GAP_NOTES = DATA / "gap_notes"
TRACKER_XLSX = DATA / "tracker.xlsx"
FOLLOWUPS = DATA / "followups.json"
ACTIONS = DATA / "widget_actions.json"
RESUMES = ROOT / "resumes"
PDF_DIR = RESUMES / "PDF"
DOCX_DIR = RESUMES / "DOCX"
CDP = "http://127.0.0.1:9222"


def load(name="profile.json"):
    f = PROFILE_DIR / name
    if not f.exists():
        sys.exit(f"Missing {f}. Copy profile.example/ to profile/ and fill it in (see docs/SETUP.md).")
    return json.loads(f.read_text())


def profile():
    return load("profile.json")


def resume_prefix(p=None):
    """'Jane_Doe_Resume' from the profile name."""
    p = p or profile()
    return "_".join(p["name"].split()) + "_Resume"


def workday_home():
    """Your school's Workday home page (profile.json: workday_home)."""
    return profile()["workday_home"]


def workday_jobs_url():
    """Your school's Workday "Find Student Jobs" page (profile.json: workday_jobs_url)."""
    return profile()["workday_jobs_url"]
