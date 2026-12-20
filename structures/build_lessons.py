"""Collect the existing demos using their two display hooks."""
import json
from pathlib import Path
from shutil import copyfile
from unittest.mock import patch

import structures

lessons = []


def title(name):
    lessons.append({"name": name, "steps": []})


def record(label, value):
    # Snapshot mutable objects before the next operation.
    lessons[-1]["steps"].append([label, repr(value)])


with patch.object(structures, "title", title), patch.object(structures, "p", record):
    for name, demo in vars(structures).items():
        if name.startswith("demo_"):
            demo()

if not lessons or any(not lesson["steps"] for lesson in lessons):
    raise ValueError("Missing lesson content")

root = Path(__file__).resolve().parent
output = root / "public"
output.mkdir(exist_ok=True)
copyfile(root / "index.html", output / "index.html")
(output / "lessons.json").write_text(json.dumps(lessons, ensure_ascii=False), encoding="utf-8")
print(f"Built {len(lessons)} topics and {sum(len(topic['steps']) for topic in lessons)} examples.")
