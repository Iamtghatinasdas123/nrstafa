# FrameManifest

Catch broken PNG exports before they reach compositing. FrameManifest checks the files an animator intended to deliver, including frames missing from the end of a render. It also checks cutout transparency and the order of shots in a single edit.

**Python 3.10+ Â· Pillow Â· MIT Â· Runs locally**

## Try it in a fresh checkout

```sh
git clone https://github.com/Iamtghatinasdas123/nrstafa.git FrameManifest
cd FrameManifest
python -m pip install .
python demo.py
framemanifest sample/scene.json
```

Expected output is `OK | 48 frames at 24 fps | 2.000s`. The demo creates four small PNGs and a two-shot manifest in a new sample directory. It refuses to overwrite that directory. With Pillow already installed, use `python framemanifest.py` instead of the installed command.

## Check an exported sequence

For files named `walk_0001.png` through `walk_0072.png` in a folder called renders, run these commands from the checkout.

```sh
python sequence.py renders walk_ 1 72 --digits 4 --fps 24 --cutout
framemanifest renders/sequence.json --json
```

Use the planned last frame even when the export stopped early. The generator reads dimensions from the first available PNG and writes a new sequence.json. It leaves an existing manifest untouched. Omit `--cutout` for opaque backgrounds. The generator accepts up to 100,000 files and expects a lowercase .png extension.

If frame 37 is missing, the report includes `render[37] walk_0037.png: missing file`. Re-export that frame and run the validator again. The manifest stays the same.

## Describe a handoff

```json
{
  "fps": 24,
  "frames": 48,
  "assets": {
    "sky": {"files": ["bg/sky.png"], "size": [1920, 1080]},
    "kite": {"files": ["kite.png"], "cutout": true}
  },
  "shots": [
    {"id": "wide", "start": 1, "end": 24, "assets": ["sky"]},
    {"id": "launch", "start": 25, "end": 48, "assets": ["sky", "kite"]}
  ]
}
```

- Use positive whole numbers for fps and total frames. Shots run in list order with unique IDs, starting at frame 1. Both ends are inclusive.
- Use forward slashes relative to the manifest. Each listed file must decode as a single PNG of at most 40 megapixels. Optional size is width then height in pixels.
- Cutouts need at least one pixel with alpha below 255 and one above zero. This catches fully opaque exports and invisible layers. It cannot judge edge quality.
- Assets may be held or reused. A shot references assets by name and does not specify per-frame exposures. For one file per frame use the sequence generator. This tool reads exports only and does not open native scene files.

## Automation

The command exits with 0 on success, 1 on validation findings and 2 for input or command errors. Use `--json` for an object with ok, errors and, on success, seconds. In Python, call `framemanifest.validate(data, manifest_directory)` with a decoded JSON object to get a list of errors.

Run `python -m unittest -v` from the checkout. See [contributing](CONTRIBUTING.md) for example tasks and the review process.
