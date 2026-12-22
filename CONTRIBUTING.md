# Contribute to FrameManifest

Start by running the demo and `python -m unittest -v`. For a bug, include the command, OS, Python and Pillow versions, a minimal manifest, and expected versus actual output. Replace production artwork with synthetic PNGs. Remove private paths and client names.

## Small contributions

- Add a test for indexed PNGs that use a palette transparency entry. Include one opaque control.
- Add a tested example for a render numbered from zero with a missing first frame. Preserve one-based shot timing.
- Document a reproducible export recipe from a specific animation editor. Include the editor version and filename pattern.

Open one focused pull request with a reproducible example and test results. For new behavior, cover a valid case and a failure case. Keep validation read-only and preserve the documented JSON fields and exit codes. Discuss changes to the manifest format in an issue first.
