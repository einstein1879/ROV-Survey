[app]
title = POGC ROV Survey
package.name = pogcrovsurvey
package.domain = com.pogc.offshore
source.dir = .
source.include_exts = py,png,jpg,jpeg,json,txt
source.exclude_dirs = .git,__pycache__,.venv,venv,bin,.buildozer
version = 1.0.0
requirements = python3,kivy==2.2.1
orientation = portrait
fullscreen = 0

# App stores its reports in Android's private writable app directory.
android.permissions =
android.api = 35
android.minapi = 23
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.allow_backup = True

[buildozer]
log_level = 2
warn_on_root = 1
