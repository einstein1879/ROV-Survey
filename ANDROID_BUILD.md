# Building the Android APK

This project is prepared for packaging with Buildozer / python-for-android.

## Easiest route: GitHub Actions

1. Create a private GitHub repository and upload the contents of this folder (including `buildozer.spec` and `.github/workflows/android-apk.yml`).
2. Open the repository's **Actions** tab.
3. Select **Build Android APK** and press **Run workflow** (or push to `main`).
4. When the workflow completes, open its run and download the `POGC-ROV-SURVEY-APK` artifact.
5. Extract the artifact and install the `.apk` on the Android phone. Android may ask you to allow installation from that source.

## Local Linux build

Install Buildozer and its Android build dependencies, then run:

```bash
buildozer -v android debug
```

The APK is written to `bin/`.

## App data

When running as an installed Android app, reports are saved in the app's private writable data directory. They are not written into the read-only packaged source folder.
