[app]
title = TRIGER RAM V2
package.name = trigerram
package.domain = org.trigerram
source.dir = .
source.include_exts = py,kv,png,jpg,json,txt
version = 2.0.0
requirements = python3,kivy
orientation = portrait
fullscreen = 0

[android]
android.api = 35
android.minapi = 23
android.archs = arm64-v8a
android.accept_sdk_license = True
android.permissions = INTERNET

[buildozer]
log_level = 2
warn_on_root = 1
