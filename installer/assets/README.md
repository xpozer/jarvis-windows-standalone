# Installer Assets

This folder contains assets used by the Windows installer.

Expected files:

```text
jarvis.ico
```

`jarvis.ico` is intentionally not generated in this repository step. Add a real icon before creating a public installer release.

If the icon file is missing, either add it or remove `SetupIconFile` from `installer/inno/JARVIS.iss` for local test builds.

Do not commit copyrighted or unlicensed icon files.
