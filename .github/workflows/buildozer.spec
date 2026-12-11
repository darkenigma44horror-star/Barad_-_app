[app]
title = Barad Analysis System
package.name = baradacademy
package.domain = org.barad.academy
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,ttf

version = 1.0.0

# پیش‌نیازهای دقیق برنامه
requirements = python3,kivy==2.2.1,https://github.com/kivymd/KivyMD/archive/refs/tags/1.2.0.zip,arabic_reshaper,python-bidi,pillow,qrcode

# جهت صفحه (عمودی)
orientation = portrait

# دسترسی‌های اندروید (دوربین برای QR و دسترسی به حافظه برای ذخیره فاکتورها)
android.permissions = CAMERA, READ_EXTERNAL_STORAGE, WRITE_EXTERNAL_STORAGE, MANAGE_EXTERNAL_STORAGE

# تنظیمات معماری پردازنده
android.archs = arm64-v8a, armeabi-v7a
android.api = 33
android.minapi = 21
android.ndk = 25b
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1