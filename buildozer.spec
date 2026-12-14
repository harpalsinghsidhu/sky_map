[app]
title = Sky Map
package.name = skymap
package.domain = org.example
source.dir = .
source.include_exts = py,png
version = 0.1
requirements = python3,kivy,plyer
orientation = portrait
fullscreen = 1
icon.filename = %(source.dir)s/icon.png
presplash.filename = %(source.dir)s/presplash.png
android.presplash_color = #0d1230
android.archs = arm64-v8a
android.api = 33
android.minapi = 21
android.accept_sdk_license = True
android.release_artifact = apk

[buildozer]
log_level = 2
warn_on_root = 1
