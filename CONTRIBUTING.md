# Contribute to FrameManifest

Start by running the demo and `python -m unittest -v`. For a bug, include the command, OS, Python and Pillow versions, a minimal manifest, and expected versus actual output. Replace production artwork with synthetic PNGs. Remove private paths and client names.

## Small contributions

- Add a test for animated PNG rejection using two synthetic frames. Include a static control.
- Add a tested example for a render numbered from zero with a missing first frame. Preserve one-based shot timing.
- Document a reproducible export recipe from a specific animation editor. Include the editor version and filename pattern.

Open one focused pull request with a reproducible example and test results. For new behavior, cover a valid case and a failure case. Keep validation read-only and preserve the documented JSON fields and exit codes. Discuss changes to the manifest format in an issue first.

## Inspector development

Open FrameManifest.html locally. The inspector is a single standalone file so artists can copy it between offline machines. Keep filenames on the device.

Run `node --test inspector.test.cjs` with Node 22 or newer and Python on PATH. This exercises the same JavaScript embedded in the page and passes generated manifests to Python.

For browser checks, install Playwright with `python -m pip install playwright`, then run `python -m playwright install chromium` and `python browser_smoke.py`. The test creates temporary PNGs, downloads reports and checks narrow and wide layouts.
