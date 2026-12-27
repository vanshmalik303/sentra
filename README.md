# Sentra

Sentra checks Android apps (APK files) for security problems and explains how to fix them.

This project is in progress. The website shows a sample report, and the scanner is being built.

## Run the website

You need Node.js 22.12 or newer.

```bash
cd web
npm install
npm run dev
```

Then open http://localhost:3000.

## Run the scanner

You need Python 3.11 or newer.

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scan.py path/to/app.apk
```

To run the API instead of a single scan:

```bash
uvicorn api:app --reload
```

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
