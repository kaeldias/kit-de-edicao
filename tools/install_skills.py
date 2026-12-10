"""Register the bundled skills for agents that open this checkout. Offline."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
MARKER = "<!-- managed by kit installer -->"


def install():
    sources = sorted((ROOT / "skills").glob("*/SKILL.md"))
    if not sources:
        sys.exit("Missing bundled skills.")
    for source in sources:
        name = source.parent.name
        body = source.read_text(encoding="utf-8-sig")
        header = re.match(r"^---\r?\n(.+?)\r?\n---(?:\r?\n|$)", body, re.S)
        if not header:
            sys.exit(f"Invalid skill header: {source}")
        for folder in (".agents", ".claude", ".github"):
            target = ROOT / folder / "skills" / name / "SKILL.md"
            if not target.resolve().is_relative_to(ROOT):
                sys.exit(f"Skill path is outside the project: {target}")
            reference = source.relative_to(ROOT).as_posix()
            content = (header.group(0).rstrip() + "\n\n" + MARKER + "\n\n"
                       + f"Read the complete skill at [{name}](../../../{reference}) "
                       + f"in the workspace ({reference}). Resolve its references relative "
                       + "to that original file. Follow the user's language.\n")
            if target.exists():
                previous = target.read_text(encoding="utf-8")
                if previous == content:
                    continue
                if MARKER not in previous.splitlines():
                    sys.exit(f"Existing user skill preserved; resolve name conflict: {target}")
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("w", encoding="utf-8", newline="\n") as out:
                out.write(content)
    print("Workspace skills ready (.agents/skills, .claude/skills, .github/skills): "
          + ", ".join(s.parent.name for s in sources))


if __name__ == "__main__":
    install()
