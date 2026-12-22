"""Check animation handoffs before compositing."""
import argparse
import csv
from framemanifest_reports import read_shots, write_html
import json
from pathlib import Path, PureWindowsPath

from PIL import Image


def positive(value):
    return type(value) is int and value > 0


def inspect_png(root, name, asset):
    if (not isinstance(name, str) or not name.strip() or ":" in name
            or PureWindowsPath(name).anchor or "\\" in name or ".." in Path(name).parts):
        return "use a relative path with forward slashes"
    try:
        path = (root / name).resolve()
        if not path.is_relative_to(root):
            return "path leaves project"
        if not path.is_file():
            return "missing file"
        with Image.open(path, formats=["PNG"]) as image:
            image.verify()
        with Image.open(path, formats=["PNG"]) as image:
            if image.width * image.height > 40_000_000 or image.is_animated:
                return "expected a single PNG up to 40 megapixels"
            if "size" in asset and list(image.size) != asset["size"]:
                return f"expected {asset['size']}, got {list(image.size)}"
            image.load()
            if asset.get("cutout"):
                low, high = image.convert("RGBA").getchannel("A").getextrema()
                if high == 0:
                    return "completely invisible"
                if low == 255:
                    return "no transparent pixels"
    except (OSError, RuntimeError, ValueError, SyntaxError, Image.DecompressionBombError):
        return "unreadable or invalid PNG"


def validate(data, root):
    """Return all actionable diagnostics in manifest order."""
    root = Path(root).resolve()
    if not isinstance(data, dict):
        return ["expected a JSON object"]
    errors = []
    for key in ("fps", "frames"):
        if not positive(data.get(key)):
            errors.append(f"{key}: expected a positive integer")
    assets = data.get("assets")
    if not isinstance(assets, dict) or not assets:
        errors.append("assets: expected a nonempty object")
        assets = {}
    for key, spec in assets.items():
        if not key.strip() or not isinstance(spec, dict):
            errors.append(f"asset {key}: expected a name and settings object")
            continue
        size = spec.get("size", [1, 1])
        if (not isinstance(size, list) or len(size) != 2 or not all(map(positive, size))
                or type(spec.get("cutout", False)) is not bool):
            errors.append(f"asset {key}: invalid size or cutout flag")
            continue
        names = spec.get("files")
        if not isinstance(names, list) or not names:
            errors.append(f"asset {key}: list the expected PNG files")
            continue
        for index, name in enumerate(names, 1):
            problem = inspect_png(root, name, spec)
            if problem:
                errors.append(f"{key}[{index}] {name}: {problem}")

    shots = data.get("shots")
    if not isinstance(shots, list) or not shots:
        return errors + ["shots: expected a nonempty list"]
    cursor = 1
    seen = set()
    for index, shot in enumerate(shots, 1):
        label = f"shot {index}"
        if not isinstance(shot, dict):
            errors.append(f"{label}: expected an object")
            continue
        key = shot.get("id")
        if not isinstance(key, str) or not key.strip() or key in seen:
            errors.append(f"{label}: missing or duplicate id")
        else:
            seen.add(key)
            label = key
        start, end = shot.get("start"), shot.get("end")
        if not positive(start) or not positive(end) or end < start:
            errors.append(f"{label}: invalid frame range")
        else:
            if start != cursor:
                kind = "gap" if start > cursor else "overlap"
                errors.append(f"{label}: {kind}, expected start {cursor}, got {start}")
            cursor = max(cursor, end + 1)
        refs = shot.get("assets")
        if not isinstance(refs, list) or not refs:
            errors.append(f"{label}: list at least one asset")
        else:
            for ref in refs:
                if not isinstance(ref, str) or ref not in assets:
                    errors.append(f"{label}: unknown asset {ref}")
    if cursor - 1 != data.get("frames"):
        errors.append(f"timeline ends at {cursor - 1}, expected {data.get('frames')}")
    return errors


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key}")
        result[key] = value
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--shots-csv", type=Path, help="override shots for this run")
    parser.add_argument("--html", type=Path, help="write a new offline report")
    args = parser.parse_args(argv)
    try:
        data = json.loads(args.manifest.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
        if args.shots_csv and isinstance(data, dict):
            data["shots"] = read_shots(args.shots_csv)
        errors = validate(data, args.manifest.parent)
        status = int(bool(errors))
    except (OSError, ValueError, RecursionError, csv.Error) as exc:
        errors, status = [str(exc)], 2
    report = {"ok": not errors, "errors": errors}
    if not errors:
        report["seconds"] = data["frames"] / data["fps"]
    if args.html:
        try:
            write_html(args.html, report)
        except OSError as exc:
            report["ok"] = False
            errors.append(f"cannot write report: {exc}")
            status = 2
    if args.json:
        print(json.dumps(report))
    elif errors:
        print("\n".join(errors))
    else:
        print(f"OK | {data['frames']} frames at {data['fps']} fps | {report['seconds']:.3f}s")
    return status


if __name__ == "__main__":
    raise SystemExit(main())
