# Android APK Generation Guide (Buildozer)

Buildozer compiles Python + Kivy projects into an Android `.apk` file. Because Buildozer requires **Linux**, Windows users should use either **Option A (WSL2 Ubuntu)** or **Option B (Google Colab)**.

---

## Important Note on `scikit-learn` & Android
`buildozer.spec` in this project is pre-configured with `python3,kivy==2.3.0,numpy,requests,urllib3,certifi,charset-normalizer,idna,sqlite3,joblib,pillow,android`.

On Android ARM64/ARMv7, cross-compiling full `scipy` / `scikit-learn` from source with `python-for-android` can be slow or fail depending on NDK version. You have **two reliable paths** for your Android APK:
1. **Recommended for fast APK builds (Pure-Python Inference):** Export the trained `LogisticRegression` weights (`coef_`, `intercept_`) and `TfidfVectorizer` vocabulary + IDF weights to JSON/NumPy arrays and compute `softmax(X @ coef.T + intercept)` directly with `numpy` on Android (identical math, zero scipy dependency!).
2. **Full API Architecture:** Keep `scikit-learn` running on a tiny free Flask/FastAPI backend and let the Kivy APK call `/chat` over HTTPS (with local SQLite caching offline).

*(For desktop Windows evaluation & demo, the full `scikit-learn` + `joblib` + `nltk` pipeline runs directly out of the box!)*

---

## Option A: Build with WSL2 (Ubuntu on Windows)

1. Install WSL2 Ubuntu (in Administrator PowerShell):
   ```powershell
   wsl --install -d Ubuntu
   ```
2. Open **Ubuntu** terminal and install Buildozer prerequisites:
   ```bash
   sudo apt update
   sudo apt install -y git zip unzip openjdk-17-jdk python3-pip autoconf libtool \
       pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev libtinfo6 \
       cmake libffi-dev libssl-dev
   pip3 install --user --upgrade buildozer cython==0.29.36
   ```
3. Copy the project into your Linux home folder (building on `/mnt/c` is much slower):
   ```bash
   cp -r /mnt/c/Users/DELL/OneDrive/Desktop/chatbot ~/smart_farming_app
   cd ~/smart_farming_app
   ```
4. *(Optional for Kannada/Hindi rendering on Android)* Copy Noto Sans Kannada & Noto Sans Devanagari `.ttf` files into `assets/fonts/`.
5. Build the Debug APK:
   ```bash
   buildozer -v android debug
   ```
6. Find your APK inside:
   ```bash
   ls -lh bin/
   ```
   Copy `bin/smartfarming-1.0.0-arm64-v8a_armeabi-v7a-debug.apk` to your Android phone, enable **"Install from Unknown Sources"**, and install!

---

## Option B: Build in Google Colab (No Local Linux Needed)

1. Zip this project folder (excluding `.venv/`).
2. Upload the zip to a new [Google Colab](https://colab.research.google.com/) notebook.
3. Run:
   ```bash
   !pip install buildozer cython==0.29.36
   !sudo apt-get update
   !sudo apt-get install -y python3-pip build-essential git python3 python3-dev \
       ffmpeg libsdl2-dev libsdl2-image-dev libsdl2-mixer-dev libsdl2-ttf-dev \
       libportmidi-dev libswscale-dev libavformat-dev libavcodec-dev zlib1g-dev \
       libgstreamer1.0 gstreamer1.0-plugins-base gstreamer1.0-plugins-good \
       openjdk-17-jdk autoconf libtool pkg-config cmake libffi-dev libssl-dev unzip
   !unzip chatbot.zip -d app
   %cd app
   !yes | buildozer -v android debug
   ```
4. Download the generated `.apk` from `app/bin/` via Colab's file sidebar!

---

## Common Troubleshooting
- **Java version error:** Confirm `java -version` shows OpenJDK 17.
- **SDK license error:** `android.accept_sdk_license = True` is already enabled in `buildozer.spec`.
- **Clean rebuild after editing `buildozer.spec`:** Run `buildozer android clean` before retrying.
