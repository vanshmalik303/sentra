# Put Sentra online with Railway

Sentra runs as two services in one Railway project. People can only reach the website. The website talks to the scanner over Railway's private network.

Start with an empty project, and add both services from this GitHub repository.

## 1. The scanner

1. Name the service `scanner`. The website uses this name to find it.
2. Set **Root Directory** to `/backend`. Railway then uses the `Dockerfile` there.
3. Attach a **volume** with the mount path `/data`. The reports are saved there.
4. Do **not** give this service a public domain. It trusts everything it is told, so only the website may reach it.
5. Two scans can run at once, and each can use up to 1 GB of memory. Give the service 2.5 GB if your plan allows it.

## 2. The website

1. Name the service `web`.
2. Set **Root Directory** to `/web`.
3. Add this variable:

   ```
   BACKEND_URL=http://scanner.railway.internal:8000
   ```

4. Under **Networking**, generate a public domain.

## 3. Check that it works

1. Open the public address and scan an app.
2. Open **My scans** and check that the report is there.
3. Redeploy `scanner`, then check that the report is still there. If it is gone, the volume is missing.

Each visitor can run 10 scans an hour. To change that, edit `MAX_SCANS` in `backend/scan_limit.py`.
