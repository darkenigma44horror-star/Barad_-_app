[app]
title = Barad Analysis System
package.name = baradacademy
package.domain = org.barad.academy
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,ttf,db,json
version = 1.0.0
requirements = python3,kivy==2.2.1,https://github.com/kivymd/KivyMD/archive/refs/tags/1.2.0.zip,arabic_reshaper,python-bidi,pillow,qrcode
orientation = portrait
fullscreen = 0
android.permissions = CAMERA,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,MANAGE_EXTERNAL_STORAGE
android.api = 33
android.minapi = 21
android.ndk = 25b
android.archs = arm64-v8a
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1
