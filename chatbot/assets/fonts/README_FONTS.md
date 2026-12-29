# Fonts for Multilingual Display (English, Kannada, Hindi)

On **Windows**, the app automatically detects `C:\Windows\Fonts\Nirmala.ttc`,
which supports Latin (English), Kannada (ಕನ್ನಡ), and Devanagari (हिंदी) out of
the box—no manual download needed.

On **Linux / Android (APK)**, copy these free open-source Google Fonts into this
folder (`assets/fonts/`) before running Buildozer:

- `NotoSansKannada-Regular.ttf` (for Kannada)
- `NotoSansDevanagari-Regular.ttf` (for Hindi)
- `NotoSans-Regular.ttf` (for English)

Download from: https://fonts.google.com/noto

The app's `backend/localization.py` automatically checks `assets/fonts/` first,
then falls back to system fonts (`Nirmala.ttc` on Windows, Noto/Lohit on Linux),
and finally Kivy's built-in `Roboto`.
