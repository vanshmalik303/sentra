# Sentra

Sentra checks Android apps (APK files) for security problems and explains how to fix them.

Upload an APK on the website, and Sentra shows a report with a score, the problems it found and how to fix them. The APK is deleted after the scan.

To use it, run the scanner API and the website at the same time, each in its own Terminal window.

## Run the website

You need Node.js 22.12 or newer.

```bash
cd web
npm install
npm run dev
```

Then open http://localhost:3000.

## Run the scanner API

You need Python 3.11 or newer.

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn api:app --reload
```

You can also scan one app without the website: `python scan.py path/to/app.apk`

## Check the code

```bash
cd backend
python -m pytest
```

```bash
cd web
npm run lint
npm test
npm run build
```

## Put it online

See [DEPLOY.md](DEPLOY.md).
