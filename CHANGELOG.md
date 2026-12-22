# Change history

## 0.4.0

- Check numbered filenames offline with a standalone browser inspector.
- Export missing filenames for rerendering or a JSON manifest for deeper checks.
- Validate the browser-to-Python handoff and exercise uploads and downloads in Chromium.
- Add a pre-commit hook for projects that keep a manifest in version control.

## 0.3.0

- Check numbered PNG folders directly with `framemanifest-sequence --check`. The original `python sequence.py` command still works from a checkout.
- Use a UTF-8 CSV shot list without changing the source JSON.
- Write standalone HTML reports with escaped diagnostics and overwrite protection.
- Check that the reference image resolves inside the sequence directory.
- Add regression coverage for indexed transparency, missing initial frames, spreadsheet errors and report output.

## 0.2.0

First public version with PNG validation, one-based shot continuity checks, a synthetic demo and JSON output.
