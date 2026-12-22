# FrameManifest

Catch broken PNG exports before they reach compositing. FrameManifest checks the files an animator intended to deliver, including frames missing from the end of a render. It also checks cutout transparency and the order of shots in a single edit.

**Offline browser inspector | Python 3.10+ | MIT**

## Try the interactive demo

[Download FrameManifest.html](https://github.com/Iamtghatinasdas123/nrstafa/raw/refs/heads/main/FrameManifest.html) and open it in a browser. If the source opens as text, save the file with the .html extension. No server or installation is required.

![Demo showing 19 of 24 expected files and three missing ranges](preview.png)

The sample has three missing ranges. Save the repair list to see exactly which five frames need another render. Then select numbered PNGs from one folder. Set the planned first and last numbers yourself if the export stopped early. Review the ignored count for files outside your pattern.

The browser reads filenames only. It checks one prefix and one padding width at a time, up to 100,000 frames. Save sequence.json alongside your artwork and use the Python command below to check the actual image data. The generated file lists every expected name, including missing ones. Add size or cutout settings for stricter checks.

## Check an existing manifest

After installing the package, run `framemanifest path/to/sequence.json --html review.html`. The report identifies missing or unreadable files. It also checks the timing of any shots defined in the manifest.

## Try it in a fresh checkout

```sh
git clone https://github.com/Iamtghatinasdas123/nrstafa.git FrameManifest
cd FrameManifest
python -m pip install .
python demo.py
framemanifest sample/scene.json
```

Expected output is `OK | 48 frames at 24 fps | 2.000s`. The demo creates four small PNGs and a two-shot manifest in a new sample directory. It refuses to overwrite that directory. With Pillow already installed, use `python framemanifest.py` instead of the installed command.

## Three ways to check a delivery

| Task | Command |
| --- | --- |
| Scan the demo folder without creating a manifest | `framemanifest-sequence sample ball- 1 4 --digits 3 --check` |
| Use shot timing from a spreadsheet | `framemanifest sample/scene.json --shots-csv shots.csv` |
| Save an offline report for review | `framemanifest sample/scene.json --html review.html` |

The [sample CSV](shots.csv) uses the exact header `id,start,end,assets`. Save as UTF-8 and separate multiple assets with a pipe, such as `sky|kite`. Shot ranges include both endpoints. The CSV replaces the shot list in memory for one run. Image paths remain relative to the JSON file.

HTML reports contain the duration on success or individual diagnostics on failure. Choose a new output name each time. Check paths and filenames before sharing a report. You can combine both options with `--json`.

## Check an exported sequence

For files named `walk_0001.png` through `walk_0072.png` in a folder called renders, run these commands from the checkout.

```sh
framemanifest-sequence renders walk_ 1 72 --digits 4 --fps 24 --cutout
framemanifest renders/sequence.json --json
```

Use the planned last frame even when the export stopped early. For a one-off scan, append `--check` to the generator command and skip the second command. A scan prints JSON for validation results and exits 1 if any checks fail. Setup errors such as a missing reference image exit 2 with a message on stderr. Without installation, use `python sequence.py` in place of `framemanifest-sequence`.

The generator reads dimensions from the first available PNG and writes a new sequence.json. It leaves an existing manifest untouched. Omit `--cutout` for opaque backgrounds. The generator accepts up to 100,000 files and expects a lowercase .png extension.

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

[Browse open tasks](https://github.com/Iamtghatinasdas123/nrstafa/issues) or read the [change history](CHANGELOG.md).

Run `python -m unittest -v` from the checkout. See [contributing](CONTRIBUTING.md) for example tasks and the review process.

## Check every commit

For projects using [pre-commit](https://pre-commit.com/), add this entry under repos in .pre-commit-config.yaml. Replace REVISION with the full commit SHA of the FrameManifest version you reviewed, and change the manifest path to match your project.

```yaml
- repo: https://github.com/Iamtghatinasdas123/nrstafa
  rev: REVISION
  hooks:
    - id: framemanifest
      args: [exports/scene.json]
```

Run `pre-commit run framemanifest --all-files` to check your setup. The hook always checks the specified manifest so a change to an image alone triggers validation. For large sequences consider running the check in CI instead of on each local commit.
