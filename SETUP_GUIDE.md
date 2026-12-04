# Class 10 Daily Quiz APK — Zero-Rebuild Live Update Setup

## 1. Ek Baar APK Banayein — Phir Kabhi Dobara Nahi Bhejna Padega!
Is project mein `MainActivity.java` aapki **GitHub Pages** (`docs/index.html`) ko load karta hai:
1. `MainActivity.java` mein `LIVE_APP_URL` aur `docs/index.html` mein `DEFAULT_REPO` + `DEFAULT_FIREBASE_URL` daalein.
2. GitHub Repo mein **Settings -> Pages -> Branch: `main`, Folder: `/docs` -> Save** karein.
3. **Actions -> Build Android APK** se `app-debug.apk` download karke dosto ko share kar dein.
4. **Baad mein koi bhi badlav:** Agar aap `docs/index.html` ya `data/config.json` (timer, break, colors) edit karte hain, toh sabhi dosto ke APK mein woh change **apne aap live aa jayega**—naya APK bhejne ki zaroorat nahi!

## 2. Roz Sirf 1 Chapter (Auto-Controlled Syllabus)
- `scripts/generate_quiz.py` mein poora Class 10th syllabus (Physics, Chemistry, Biology, SST, English, Hindi) chapter-by-chapter set hai.
- Roz **sirf 1 chapter** ke 2 sets (25+25 = 50 MCQs) generate hote hain aur agle din agla chapter aata hai.
- Time badalne ke liye GitHub **Variables** mein `QUIZ_TIME_IST` (e.g. `07:00`) set karein.
