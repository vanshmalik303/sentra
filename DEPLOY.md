# Put Sentra online with Vercel

`vercel.json` runs the website and the scanner in one Vercel project. People can only reach the website. The website talks to the scanner over a private link.

Online, Sentra also needs two kinds of storage:

- **Vercel Blob** holds each APK until its scan is done. Vercel does not let a website receive files over 4.5 MB, so the browser puts the APK here.
- **Postgres** holds the reports and the scan limits.

## Steps

1. Log in and connect this folder to a new project:

   ```bash
   npx vercel@latest login
   npx vercel@latest link
   ```

2. In the project, open **Storage** and create a **Blob** store. Choose **Private**, and turn on **Add a read-write token env var to this connection**.
3. In **Storage**, create a **Neon** Postgres database and connect it to the project.
4. Check that the project now has the variables `BLOB_READ_WRITE_TOKEN` and `DATABASE_URL`.
5. Put it online:

   ```bash
   npx vercel@latest deploy --prod
   ```

Create the storage before you deploy. If you add it later, deploy again.

A push to GitHub does not update the site. Run step 5 again after a change, or install [Vercel's GitHub app](https://github.com/apps/vercel) and connect the repository in the project settings.

## Check that it works

1. Scan an app that is bigger than 5 MB. This shows that Blob works.
2. Open **My scans** and check that the report is there. This shows that Postgres works.

## Limits

One visitor can run 10 scans an hour, and everyone together can run 30 a day. The daily limit keeps Sentra inside the free plan: Vercel locks the Blob storage for 30 days after 2,000 operations in a month. To change the limits, edit `backend/scan_limit.py`.
