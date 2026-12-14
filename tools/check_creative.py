"""Inspect optional tools offline. Only --render runs the trusted local renderer."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def inventory(root):
    styles = sorted(p.parent.name for p in (root / "styles").glob("*/STYLE.md")
                    if p.is_file() and not p.parent.name.startswith("_"))
    commands = ("node", "ffmpeg", "ffprobe", "agent-reach", "skillspector")
    return {
        "commands": {cmd: bool(shutil.which(cmd)) for cmd in commands},
        "renderer": (root / "core/render/video.mjs").is_file(),
        "style_count": len(styles),
        "styles": styles,
    }


def run(*args, cwd):
    return subprocess.run(args, cwd=cwd, timeout=120, check=True,
                          capture_output=True, text=True, errors="replace").stdout


def render(root, info):
    missing = [k for k in ("node", "ffmpeg", "ffprobe") if not info["commands"][k]]
    if not info["renderer"]:
        missing.append("core/render/video.mjs")
    if missing:
        raise ValueError("Missing: " + ", ".join(missing))
    with tempfile.TemporaryDirectory(prefix="kit-render-") as folder:
        demo = Path(folder)
        (demo / "index.html").write_text(
            '<!doctype html><meta charset="utf-8"><style>'
            'body{background:#142738;color:#fff2cd;font:32px Georgia;margin:40px}'
            'hr{border:2px solid #f3ab50;margin:16px 0}</style>'
            'Cena 01<hr id="line"><script>window.DUR=1;'
            'window.render=t=>{document.getElementById("line").style.width='
            '(40+t*180)+"px"};window.READY=true</script>', encoding="utf-8")
        video = demo / "test.mp4"
        run("node", "core/render/video.mjs", demo, "--size", "360x640", "--fps",
            "24", "--workers", "1", "--out", video, cwd=root)
        probe = run("ffprobe", "-v", "error", "-select_streams", "v:0",
                    "-show_entries", "stream=width,height,codec_name,avg_frame_rate",
                    "-of", "json", video, cwd=demo)
        stream = json.loads(probe)["streams"][0]
        hashes = run("ffmpeg", "-v", "error", "-xerror", "-i", video,
                     "-map", "0:v:0", "-f", "framemd5", "-", cwd=demo)
        frames = [line.split(",")[-1].strip() for line in hashes.splitlines()
                  if line and not line.startswith("#")]
        if ((stream["width"], stream["height"]) != (360, 640)
                or stream["codec_name"] != "h264" or stream["avg_frame_rate"] != "24/1"
                or len(frames) != 24 or len(set(frames)) < 2):
            raise ValueError("Unexpected dimensions, codec, timing or static video")
        return dict(stream, decoded=len(frames), distinct=len(set(frames)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--library", type=Path, default=os.getenv("LEMO_OPUSCAR_HOME")
                        or Path.home() / "lemo-opuscar")
    parser.add_argument("--render", action="store_true",
                        help="Run local Lemo code on a temporary synthetic scene")
    args = parser.parse_args()
    root = args.library.expanduser().resolve()
    info = inventory(root)
    if args.render:
        try:
            info["test"] = render(root, info)
        except (OSError, ValueError, KeyError, IndexError, subprocess.SubprocessError) as exc:
            info["error"] = str(exc)
            if getattr(exc, "stderr", None):
                print(str(exc.stderr)[-800:], file=sys.stderr)
    print(json.dumps(info, indent=2))
    return int("error" in info)


if __name__ == "__main__":
    raise SystemExit(main())
