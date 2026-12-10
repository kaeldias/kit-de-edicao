"""Check relative links and heading anchors in the kit's Markdown files.

Confere links relativos e âncoras de títulos nos arquivos Markdown do kit.
Third-party skills (folders under skills/ with their own LICENSE) are skipped.
"""
import argparse
from pathlib import Path
import re
import sys
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
SKIP = {".git", ".venv", ".agents", ".claude", "node_modules", "saidas", "projeto-inicial"}
LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
FENCE = re.compile(r"^```.*?^```", re.S | re.M)
CODE = re.compile(r"`[^`\n]*`")


def slug(title):
    title = re.sub(r"[`*_]|!?\[([^\]]*)\]\([^)]*\)", lambda m: m.group(1) or "", title.strip().lower())
    return re.sub(r"[^\w\- ]", "", title).replace(" ", "-")


def anchors(path):
    text = FENCE.sub("", path.read_text(encoding="utf-8"))
    return {slug(m.group(1)) for m in re.finditer(r"^#{1,6}\s+(.+?)\s*#*$", text, re.M)}


def skipped(rel):
    if SKIP.intersection(rel.parts) or rel.parts[:2] == (".github", "skills"):
        return True
    return rel.parts[0] == "skills" and len(rel.parts) > 2 and (ROOT / "skills" / rel.parts[1] / "LICENSE").exists()


def main():
    global ROOT
    parser = argparse.ArgumentParser(description="Check relative links and anchors in Markdown files.")
    parser.add_argument("pasta", nargs="?", type=Path, default=ROOT, help="kit folder (default: this kit)")
    ROOT = parser.parse_args().pasta.resolve()
    problems = 0
    for page in sorted(ROOT.rglob("*.md")):
        rel = page.relative_to(ROOT)
        if skipped(rel):
            continue
        text = CODE.sub("", FENCE.sub("", page.read_text(encoding="utf-8")))
        for match in LINK.finditer(text):
            target = match.group(1).strip("<>")
            if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target):
                continue
            path, _, fragment = target.partition("#")
            # %20 and other escapes name the same file or heading as the plain text.
            path, fragment = unquote(path), unquote(fragment)
            destination = (page.parent / path).resolve() if path else page
            if not destination.exists():
                print(f"{rel.as_posix()}: missing file / arquivo ausente -> {target}")
                problems += 1
            elif fragment and destination.suffix == ".md" and fragment.lower() not in anchors(destination):
                print(f"{rel.as_posix()}: missing anchor / âncora ausente -> {target}")
                problems += 1
    print(f"Links checked / links conferidos: {problems} problem(s) / problema(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
