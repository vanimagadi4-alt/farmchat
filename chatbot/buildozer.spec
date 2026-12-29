[app]

# (str) Title of your application
title = Smart Farming Assistant

# (str) Package name
package.name = smartfarming

# (str) Package domain (needed for android/ios packaging)
package.domain = org.smartfarming

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (let empty to include all the files)
source.include_exts = py,png,jpg,jpeg,kv,atlas,json,csv,joblib,ttf,ttc,otf,db,txt

# (list) Source files to exclude (let empty to not exclude anything)
source.exclude_dirs = tests,docs,scripts,.venv,venv,.git,__pycache__,.pytest_cache,bin,.buildozer

# (str) Application versioning
version = 1.0.0

# (list) Application requirements
# Note: Buildozer cross-compiles pure-Python & python-for-android recipes.
# For scikit-learn/scipy on Android, see docs/06_ANDROID_APK_GUIDE.md
requirements = python3,kivy==2.3.2,numpy,scipy,scikit-learn,requests,urllib3,certifi,charset-normalizer,idna,sqlite3,joblib,pillow,python-dotenv,android

# (str) Supported orientation (landscape, portrait or all)
orientation = portrait

# (bool) Indicate if the application should be fullscreen or not
fullscreen = 0

# (list) Permissions
android.permissions = INTERNET,ACCESS_NETWORK_STATE,RECORD_AUDIO

# (int) Target Android API
android.api = 33

# (int) Minimum API your APK/AAB will support
android.minapi = 21

# (str) Android NDK version to use
android.ndk = 25b

# (bool) If True, automatically accept SDK license agreements
android.accept_sdk_license = True

# (list) The Android archs to build for
android.archs = arm64-v8a,armeabi-v7a

# (bool) Enable AndroidX support
android.enable_androidx = True

[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug)
log_level = 2

# (int) Display warning if buildozer is run as root (0 = False, 1 = True)
warn_on_root = 1
