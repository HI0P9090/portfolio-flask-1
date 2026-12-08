"""A tiny JSON-file store that holds everything the admin can edit."""
import json
import os
import threading
import uuid
from contextlib import contextmanager
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_FILE = DATA_DIR / "content.json"

STATUSES = ("Loading", "Completed")

_lock = threading.Lock()


def new_id():
    return uuid.uuid4().hex[:8]


def default_content():
    """What the site shows the very first time (before anything is edited)."""
    core = ["Python", "C++", "Graphic Design", "Soldering"]
    more = ["HTML & CSS", "JavaScript", "UI/UX Prototyping", "Git & VS Code", "Welding"]
    return {
        "about": {
            "greeting": "Hello, I am",
            "full_name": "Duke Lance E. Torres",
            "short_name": "Lance Torres",
            "role": "Aspiring Full Stack IT Student",
            "tag": "BSIT // FEU CAVITE",
            "photo": "assets/images/torresPhoto.png",
            "paragraphs": [
                "I am currently taking **BSIT at FEU Cavite - Philippines**. "
                "Learning every opportunity I get in this course—building hands-on skills "
                "across **Python**, **C++**, **Graphic Design**, **Soldering/Welding**, "
                "and modern web development."
            ],
        },
        "skills": (
            [{"id": new_id(), "name": n, "group": "core"} for n in core]
            + [{"id": new_id(), "name": n, "group": "more"} for n in more]
        ),
        "certificates": [
            {"id": new_id(), "name": "Cyber security", "status": "Completed",
             "img": "assets/certificates/bsit-degree.png"},
            {"id": new_id(), "name": "Resume", "status": "Loading",
             "img": "assets/resume/resume.png"},
            {"id": new_id(), "name": "TESDA National Certificate", "status": "Completed",
             "img": "assets/certificates/ncII.jpg"},
            {"id": new_id(), "name": "TESDA National Certificate", "status": "Completed",
             "img": "assets/certificates/ncII.jpg"},
        ],
        "projects": [
            {
                "id": new_id(),
                "tag": "01 // Featured Build",
                "title": "Pomadoro Timer WebApp",
                "description": (
                    "Pomodoro Timer with added tasks featurewith working alarms and some "
                    "snappy UI. Inspired by marvel anti-hero Task Master"
                ),
                "stack": ["HTML/CSS", "JavaScript"],
                "url": "https://relaxed-cendol-9e1382.netlify.app/",
            },
            {
                "id": new_id(),
                "tag": "02 // Web Platform",
                "title": "Strava-Like Web Dashboard",
                "description": (
                    "Companion performance dashboard focusing on responsive UI cards, "
                    "progress summaries, and interactive user activity feeds."
                ),
                "stack": ["HTML", "UI Design", "CSS", "Graphic Design"],
                "url": "https://hi0p9090.github.io/finals-website-final/",
            },
        ],
        "contact": {
            "email": "torreslance699@gmail.com",
            "phone": "0995-019-8246",
            "socials": [
                {"key": "instagram", "name": "Instagram", "label": "IG / X: @lanceto_",
                 "url": "https://www.instagram.com/lanceto_/"},
                {"key": "facebook", "name": "Facebook", "label": "FB: Duke Lance",
                 "url": "https://www.facebook.com/duke.lance.e.torres/"},
                {"key": "github", "name": "GitHub", "label": "GitHub / ID: HI0P9090",
                 "url": "https://github.com/HI0P9090"},
            ],
        },
    }


def _write(data):
    DATA_DIR.mkdir(exist_ok=True)
    tmp = DATA_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, DATA_FILE)  # atomic: a crash can't leave a half-written file


def _read():
    if not DATA_FILE.exists():
        data = default_content()
        _write(data)
        return data
    try:
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        # Corrupted file: keep a copy and start fresh instead of crashing.
        os.replace(DATA_FILE, DATA_FILE.with_suffix(".json.bak"))
        data = default_content()
        _write(data)
        return data
    for key, value in default_content().items():
        data.setdefault(key, value)
    return data


def load():
    with _lock:
        return _read()


@contextmanager
def edit():
    """with store.edit() as data: ...change data...  -> saved when the block ends."""
    with _lock:
        data = _read()
        yield data
        _write(data)
