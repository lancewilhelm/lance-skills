#!/usr/bin/env python3
"""Check that the skills are well formed and that everything they refer to exists."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
MODE = SKILLS / "lance-mode"
errors = []


def prose(text):
    """Drop fenced examples, which describe other repos."""
    return re.sub(r"^```.*?^```", "", text, flags=re.M | re.S)


for folder in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
    text = (folder / "SKILL.md").read_text()
    front = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not front:
        errors.append(f"{folder.name}: no frontmatter")
        continue
    name = re.search(r"^name: *(\S+)$", front[1], re.M)
    description = re.search(r"^description: *(.+)$", front[1], re.M)
    if not name or name[1] != folder.name:
        errors.append(f"{folder.name}: the name does not match the folder")
    if not description or len(description[1]) > 1024:
        errors.append(f"{folder.name}: the description is missing or longer than 1024 characters")

stack = [p for p in SKILLS.rglob("*.md") if p.relative_to(SKILLS).parts[0] not in ("morning-intel", "plain-english")]
for path in stack:
    text = prose(path.read_text())
    refs = re.findall(r"\]\((?!https?:)([^)#]+)", text)
    refs += re.findall(r"`(\.\./[\w./-]+\.md|playbooks/[\w-]+\.md|models\.md)`", text)
    for ref in refs:
        if not (path.parent / ref).exists():
            errors.append(f"{path.relative_to(ROOT)}: broken path {ref}")

# The index in SKILL.md and the principle files must list the same names, in the same group.
router = (MODE / "SKILL.md").read_text()
headings = {}
for path in (MODE / "principles").glob("*.md"):
    headings[path.stem] = set(re.findall(r"^## (.+)$", path.read_text(), re.M))
    section = router.split(f"(principles/{path.name})", 1)[-1].split("\n**[", 1)[0].split("\n## ", 1)[0]
    indexed = {n.rstrip(".") for n in re.findall(r"^- \*\*(.+?)\*\*", section, re.M)}
    for missing in sorted(indexed ^ headings[path.stem]):
        errors.append(f"principles/{path.name}: '{missing}' is not in both the index and the file")

known = set().union(*headings.values())
for path in (MODE / "playbooks").glob("*.md"):
    if f"playbooks/{path.name}" not in router:
        errors.append(f"playbooks/{path.name}: not in the routing table")
    line = re.search(r"^Principles that usually apply: (.+)\.$", path.read_text(), re.M)
    rest = line[1] if line else ""
    for principle in sorted(known, key=len, reverse=True):
        rest = rest.replace(principle, "")
    if not line or rest.strip(", "):
        errors.append(f"playbooks/{path.name}: unknown principle '{rest.strip(', ')}'")

print("\n".join(errors) or f"ok: {len(stack)} files, {len(known)} principles")
sys.exit(bool(errors))
