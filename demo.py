"""Generate a tiny synthetic animation handoff in a fresh directory."""
import json
from pathlib import Path
from PIL import Image, ImageDraw


def generate(folder):
    folder.mkdir()
    files = []
    for i in range(4):
        frame = Image.new("RGBA", (128, 128))
        x = 10 + 25 * i
        ImageDraw.Draw(frame).ellipse((x, 44, x+32, 76), fill="#ffb449", outline="black", width=3)
        files.append(f"ball-{i+1:03}.png")
        frame.save(folder / files[-1])
    manifest = {
        "fps": 24, "frames": 48,
        "assets": {"ball": {"files": files, "size": [128, 128], "cutout": True}},
        "shots": [
            {"id": "roll", "start": 1, "end": 24, "assets": ["ball"]},
            {"id": "hold", "start": 25, "end": 48, "assets": ["ball"]},
        ],
    }
    (folder / "scene.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


if __name__ == "__main__":
    generate(Path("sample"))
