"""Build a manifest for one numbered PNG sequence, including missing frames."""
import argparse
import json
from pathlib import Path
from PIL import Image


def build(folder, prefix, digits, first, last, fps, cutout=False):
    if not (1 <= digits <= 10 and 0 <= first <= last < 10**digits
            and last - first < 100000 and fps > 0):
        raise ValueError("check frame bounds, padding, fps and the 100000-frame limit")
    if any(c in prefix for c in "/\\:"):
        raise ValueError("prefix must be a filename prefix")
    names = [f"{prefix}{n:0{digits}d}.png" for n in range(first, last + 1)]
    reference = next((folder / name for name in names if (folder / name).is_file()), None)
    if reference is None:
        raise ValueError("no matching PNGs in the requested range")
    if not reference.resolve().is_relative_to(folder.resolve()):
        raise ValueError("reference leaves project")
    with Image.open(reference, formats=["PNG"]) as image:
        size = list(image.size)
    return {
        "fps": fps, "frames": len(names),
        "assets": {"render": {"files": names, "size": size, "cutout": cutout}},
        "shots": [{"id": "render", "start": 1, "end": len(names), "assets": ["render"]}],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("prefix")
    parser.add_argument("first", type=int)
    parser.add_argument("last", type=int)
    parser.add_argument("--digits", type=int, default=4)
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--cutout", action="store_true")
    parser.add_argument("--check", action="store_true", help="validate without writing a manifest")
    args = parser.parse_args(argv)
    check = vars(args).pop("check")
    try:
        data = build(**vars(args))
        if check:
            from framemanifest import validate
            errors = validate(data, args.folder)
            print(json.dumps({"ok": not errors, "errors": errors}))
            return int(bool(errors))
        with (args.folder / "sequence.json").open("x", encoding="utf-8") as output:
            json.dump(data, output, indent=2)
    except (ValueError, OSError, SyntaxError, Image.DecompressionBombError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
