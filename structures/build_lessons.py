"""Collect the existing demos using their two display hooks."""
import json
from pathlib import Path
from shutil import copyfile
from unittest.mock import patch

import structures

lessons = []


def title(name):
    lessons.append({"name": name, "steps": [], "cards": []})


def record(label, value):
    # Snapshot mutable objects before the next operation.
    if isinstance(value, dict):
        cards = [f"{key!r} → {item!r}" for key, item in value.items()]
    elif isinstance(value, (list, tuple, set, frozenset)):
        cards = [repr(item) for item in value]
    else:
        cards = []
    lessons[-1]["cards"].append(cards or [repr(value)])
    lessons[-1]["steps"].append([label, repr(value)])


with patch.object(structures, "title", title), patch.object(structures, "p", record):
    for name, demo in vars(structures).items():
        if name.startswith("demo_"):
            demo()

if not lessons or any(not lesson["steps"] for lesson in lessons):
    raise ValueError("Missing lesson content")

root = Path(__file__).resolve().parent
guides = json.loads((root / "guides.json").read_text(encoding="utf-8"))
for lesson in lessons:
    if lesson["name"] == "list":
        continue  # List operations have their own movement animations.
    lesson["guides"] = []
    for row in guides[lesson["name"]]:
        key, title, setup, operation, before, during, intro, action, summary, cost, *target = row
        if target:
            lines = [setup, operation, f"print({target[0]})"]
        else:
            lines = [setup, f"result = {operation}", "print(result)"]
        lesson["guides"].append({
            "key": key, "title": title, "lines": lines, "cost": cost,
            "notes": [intro, action, summary],
            "frames": [before.split("|"), during.split("|")],
        })

output = root / "public"
output.mkdir(exist_ok=True)
copyfile(root / "index.html", output / "index.html")
(output / "lessons.json").write_text(json.dumps(lessons, ensure_ascii=False), encoding="utf-8")
print(f"Built {len(lessons)} topics and {sum(len(topic['steps']) for topic in lessons)} examples.")
