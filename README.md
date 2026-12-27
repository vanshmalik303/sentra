# Sentra

**Find security problems in an Android app before you release it.**

**[Try it online](https://sentra-tan-seven.vercel.app)** or look at a [sample report](https://sentra-tan-seven.vercel.app/scans/sample).

Drop an APK file on the page. Sentra reads it, gives it a score, and explains each problem: where it is, the proof, why it matters and how to fix it.

![A Sentra report that gives the app InsecureBankv2 28 out of 100](docs/report.jpg)

*A real scan of [InsecureBankv2](https://github.com/dineshshetty/Android-InsecureBankv2), an app that is insecure on purpose.*

## What it checks

| Check | Example problem |
| --- | --- |
| Debug mode | Someone with the phone can read the app's private data |
| Unencrypted HTTP | The app may send data that others on the Wi-Fi can read |
| Open parts | Other apps can open private screens or read stored data |
| Passwords and API keys | A secret key was left inside the app |
| App signature | The app is signed with a test key, or not at all |
| Backups | Private data can be copied out through a backup |
| Old Android versions | The app supports versions with known security holes |
| Permissions | The app asks for the camera, contacts, messages and so on |

Every problem names its group in the [OWASP Mobile Top 10](https://owasp.org/www-project-mobile-top-10/).

![One problem opened, with its proof, why it matters and how to fix it](docs/finding.jpg)

## How it works

![The Sentra home page, where you drop an APK file](docs/home.jpg)

```mermaid
flowchart LR
    A[Browser] -->|APK file| B[Website<br/>Next.js]
    B -->|APK file| C[Scanner API<br/>FastAPI]
    C -->|starts| D[Scan process<br/>1 GB and 60 seconds at most]
    D -->|report| C
    C -->|saves| E[(SQLite, or<br/>Postgres online)]
```

- **The app is only read.** Sentra never installs or runs it.
- **Each scan has its own process** with a memory and time limit, so a harmful file cannot take the whole site down.
- **The APK is deleted** right after the scan. Only the report is kept.
- **Reports are private.** A secret cookie links them to your browser, so there is no account to make.
- **Found keys are never shown in full**, because reports get shared.

## The score

Every app starts at 100. A critical problem takes away 30 points, a high one 15, a medium one 8 and a low one 3. This is Sentra's own scale, not an official rating.

## What it cannot do

- It looks for weak security, **not for viruses**. A harmful app can still get a high score.
- It reads settings and files, but it does not study how the code behaves.
- Some findings are there on purpose, so check each one before you change it.

## Run it yourself

You need Python 3.11 or newer and Node.js 22.12 or newer. Use two Terminal windows.

**1. Start the scanner**

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn api:app --reload
```

**2. Start the website**

```bash
cd web
npm install
npm run dev
```

Then open http://localhost:3000.

You can also scan an app without the website. In `backend`, run `python scan.py path/to/app.apk`.

## Run the tests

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

## Where things are

| Folder | What is in it |
| --- | --- |
| `backend/scanner` | The security checks and the report |
| `backend/api.py` | The API that the website talks to |
| `web/app` | The pages |
| `web/components` | The upload box, the report and the other parts of the pages |

To put Sentra online, see [DEPLOY.md](DEPLOY.md). To see what was built and what is next, see [ROADMAP.md](ROADMAP.md).

Only scan apps that you own or have permission to test.
