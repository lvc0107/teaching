"""Collect the existing demos using their two display hooks."""
import ast
import json
import inspect
import linecache
from pathlib import Path
from shutil import copyfile
from unittest.mock import patch

import structures

lessons = []
source_call_counts = {}


def python_web_source(source, call_index):
    try:
        module = ast.parse(source)
    except SyntaxError:
        return [source]
    calls = [
        statement.value for statement in module.body
        if isinstance(statement, ast.Expr) and isinstance(statement.value, ast.Call)
        and isinstance(statement.value.func, ast.Name) and statement.value.func.id == "p"
    ]
    if not calls:
        return [source]
    selected = call_index % len(calls)
    output = []
    current_call = 0
    for statement in module.body:
        if isinstance(statement, ast.Expr) and isinstance(statement.value, ast.Call) \
                and isinstance(statement.value.func, ast.Name) and statement.value.func.id == "p":
            call = statement.value
            if len(call.args) < 2:
                continue
            output.append(f"result = {ast.unparse(call.args[1])}")
            if current_call == selected:
                output.append("print(result)")
                break
            current_call += 1
        else:
            output.append(ast.unparse(statement))
    return output or [source]


def title(name):
    lessons.append({"name": name, "steps": [], "cards": [], "sources": [], "web_sources": [], "memory": []})


def memory_cards(value):
    if isinstance(value, dict):
        return [f"{key!r} → {item!r}" for key, item in value.items()]
    if isinstance(value, (list, tuple, set, frozenset)):
        return [repr(item) for item in value]
    if isinstance(value, bytearray):
        return [str(item) for item in value]
    if isinstance(value, structures.deque):
        return [repr(item) for item in value]
    if isinstance(value, structures.UserList):
        return [repr(item) for item in value.data]
    if isinstance(value, structures.UserDict):
        return [f"{key!r} → {item!r}" for key, item in value.data.items()]
    if isinstance(value, structures.ChainMap):
        return [f"map {index + 1}: {mapping!r}" for index, mapping in enumerate(value.maps)]
    return None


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
    frame = inspect.currentframe().f_back
    source = linecache.getline(frame.f_code.co_filename, frame.f_lineno).strip()
    source_key = (frame.f_code.co_filename, frame.f_lineno)
    call_index = source_call_counts.get(source_key, 0)
    source_call_counts[source_key] = call_index + 1
    lessons[-1]["sources"].append(source)
    lessons[-1]["web_sources"].append(python_web_source(source, call_index))
    memories = []
    for name, item in frame.f_locals.items():
        cards = memory_cards(item)
        if cards is not None:
            memories.append({"name": name, "cards": cards[:12]})
        if len(memories) == 4:
            break
    lessons[-1]["memory"].append(memories)


with patch.object(structures, "title", title), patch.object(structures, "p", record):
    for name, demo in vars(structures).items():
        if name.startswith("demo_"):
            demo()

if not lessons or any(not lesson["steps"] for lesson in lessons):
    raise ValueError("Missing lesson content")

root = Path(__file__).resolve().parent
guides = json.loads((root / "guides.json").read_text(encoding="utf-8"))
space_complexities = {
    "slices [start:stop:step]": ["O(k)", "O(k)"],
    "tuple": ["O(1)", "O(1)"],
    "dict": ["O(1)", "O(1)"],
    "set": ["O(1)", "O(1)"],
    "frozenset": ["O(n + m)", "O(min(n, m))"],
    "sorted() vs list.sort()": ["O(n)", "O(n)"],
    "copy vs deepcopy": ["O(n)", "O(N)"],
    "range": ["O(n)", "O(1)"],
    "str": ["O(n)", "O(n)"],
    "bytes": ["O(n)", "O(n)"],
    "bytearray (mutable, also supports bytes methods)": ["O(1)", "O(k)"],
    "Counter": ["O(u)", "O(k)"],
    "defaultdict": ["O(n)", "O(1)"],
    "OrderedDict": ["O(1)", "O(1)"],
    "deque": ["O(1)", "O(1)"],
    "namedtuple": ["O(1)", "O(n)"],
    "ChainMap": ["O(1)", "O(1)"],
    "UserDict": ["O(1)", "O(k)"],
    "UserList": ["O(1)", "O(k)"],
    "UserString": ["O(n)", "O(n)"],
    "itertools (iterators displayed using list(...))": ["O(k)", "O(k)"],
    "ASCII and UTF-8": ["O(1)", "O(n)"],
    "bool / None": ["O(1)", "O(1)"],
    "int": ["O(1)", "O(1)"],
    "float": ["O(1)", "O(1)"],
    "Decimal": ["O(1)", "O(1)"],
    "Fraction / complex": ["O(1)", "O(1)"],
    "built-in numeric functions": ["O(1)", "O(1)"],
}
for lesson in lessons:
    if lesson["name"] == "list":
        continue  # List operations have their own movement animations.
    lesson["guides"] = []
    complexities = space_complexities[lesson["name"]]
    if len(complexities) != len(guides[lesson["name"]]):
        raise ValueError(f"Space complexity count does not match {lesson['name']}")
    for row, space in zip(guides[lesson["name"]], complexities):
        key, title, setup, operation, before, during, intro, action, summary, cost, *target = row
        if target:
            lines = [setup, operation, f"print({target[0]})"]
        else:
            lines = [setup, f"result = {operation}", "print(result)"]
        lesson["guides"].append({
            "key": key, "title": title, "lines": lines, "cost": cost, "space": space,
            "notes": [intro, action, summary],
            "frames": [before.split("|"), during.split("|")],
        })

output = root / "public"
output.mkdir(exist_ok=True)
copyfile(root / "index.html", output / "index.html")
copyfile(root / "append-complexity.html", output / "append-complexity.html")
(output / "lessons.json").write_text(json.dumps(lessons, ensure_ascii=False), encoding="utf-8")
print(f"Built {len(lessons)} topics and {sum(len(topic['steps']) for topic in lessons)} examples.")
