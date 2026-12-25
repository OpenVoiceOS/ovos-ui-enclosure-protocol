"""Compare the documentation with ovos_ui_enclosure_protocol/listener.py.

Reads the source as an AST. Imports only the standard library.
"""
import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
errors = []


def fail(text):
    errors.append(text)


tree = ast.parse((ROOT / "ovos_ui_enclosure_protocol/listener.py").read_text())
cls = next(n for n in tree.body
           if isinstance(n, ast.ClassDef) and n.name == "EnclosureProtocolListener")

events = {}  # callback -> (topic or SpecMessage member, gated)
for node in cls.body:
    if isinstance(node, ast.Assign) and node.targets[0].id in ("CORE_EVENTS", "ENCLOSURE_EVENTS"):
        for key, value in zip(node.value.keys, node.value.values):
            topic, gated = value.elts
            topic = topic.attr if isinstance(topic, ast.Attribute) else topic.value
            events[key.value] = (topic, gated.value)

# topic of each callback as the class docstring states it
stated = dict(re.findall(r"^\s*(on_\w+):[^\n]*?``([^`\s]+)``", ast.get_docstring(cls), re.M))

methods = [n for n in cls.body if isinstance(n, ast.FunctionDef)]
init = next(m for m in methods if m.name == "__init__")
keywords = {a.arg for a in init.args.args} - {"self"}
public = {m.name for m in methods if not m.name.startswith("_")}

if set(events) != keywords - {"bus"}:
    fail(f"event maps and constructor differ: {set(events) ^ (keywords - {'bus'})}")

# callback tables of the message contract
documented = {}
heading = ""
for line in (ROOT / "docs/enclosure-protocol.md").read_text().splitlines():
    if line.startswith("## "):
        heading = line
    if not line.startswith("| `on_"):
        continue
    cells = [c.strip().strip("`") for c in line.strip("|").split("|")]
    name, topic = cells[0], cells[1]
    if name in documented:
        fail(f"{name} is in two rows")
    documented[name] = topic
    if name not in events:
        fail(f"{name} is not a callback")
        continue
    source, gated = events[name]
    if topic != stated.get(name):
        fail(f"{name}: table topic {topic}, docstring topic {stated.get(name)}")
    if source.isupper():
        if cells[2] != source:
            fail(f"{name}: table member {cells[2]}, source member {source}")
    elif topic != source:
        fail(f"{name}: table topic {topic}, event map topic {source}")
    if ("(gated)" in heading) != gated:
        fail(f"{name}: gate flag is {gated}, table heading is {heading!r}")
for name in sorted(set(events) - set(documented)):
    fail(f"{name} has no table row")

# method table
listener_page = (ROOT / "docs/listener.md").read_text()
rows = set(re.findall(r"^\| `(\w+)(?:\([^`]*\))?` \|", listener_page, re.M))
if rows != public:
    fail(f"method table and class differ: {rows ^ public}")

gated_names = {name for name, (_, gated) in events.items() if gated}
sentence = re.search(r"^Six callbacks animate the mouth: (.*)$", listener_page, re.M)
listed = set(re.findall(r"`(on_\w+)`", sentence.group(1))) if sentence else set()
if listed != gated_names or len(gated_names) != 6:
    fail(f"mouth sentence and gate flags differ: {listed ^ gated_names}")

index = (ROOT / "docs/index.md").read_text()
if f"connects {len(events)} bus events" not in index:
    fail(f"index.md does not state {len(events)} bus events")

# Python examples
init_tree = ast.parse((ROOT / "ovos_ui_enclosure_protocol/__init__.py").read_text())
exported = next(ast.literal_eval(n.value) for n in init_tree.body
                if isinstance(n, ast.Assign) and n.targets[0].id == "__all__")
pages = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
blocks = 0
for page in pages:
    for code in re.findall(r"^```python\n(.*?)^```", page.read_text(), re.M | re.S):
        blocks += 1
        for node in ast.walk(ast.parse(code)):
            if isinstance(node, ast.ImportFrom) and node.module == "ovos_ui_enclosure_protocol":
                for alias in node.names:
                    if alias.name not in exported:
                        fail(f"{page.name}: {alias.name} is not exported")
            if not isinstance(node, ast.Call):
                continue
            func = node.func
            if isinstance(func, ast.Name) and func.id == "EnclosureProtocolListener":
                for kw in node.keywords:
                    if kw.arg not in keywords:
                        fail(f"{page.name}: unknown argument {kw.arg}")
            elif (isinstance(func, ast.Attribute) and isinstance(func.value, ast.Attribute)
                    and func.value.attr == "listener" and func.attr not in public):
                fail(f"{page.name}: unknown method {func.attr}")

print(f"compared {len(events)} callbacks, {len(documented)} table rows, "
      f"{len(public)} methods, {blocks} Python blocks")
print("not compared: data keys, EnclosureAPI methods and other facts of sibling repositories")
for error in errors:
    print(error)
sys.exit(1 if errors else 0)
