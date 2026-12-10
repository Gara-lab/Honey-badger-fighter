# Setup

## 1. Discord webhook
1. Open your private Discord server.
2. Server Settings > Integrations > Webhooks > New Webhook.
3. Pick the channel. Click Copy Webhook URL.

## 2. GitHub repository
1. Create a new repository. Set it to **Private**.
2. Upload the content of the `V1_Git` folder only. `V1_Git` holds exactly what GitHub needs. Do not upload `V1`.
3. Option A, git push (copies everything):
   ```
   cd V1_Git
   git init
   git add .
   git commit -m "init"
   git branch -M main
   git remote add origin <your repo URL>
   git push -u origin main
   ```
   Option B, browser (the upload skips folders that start with a dot):
   1. Drag and drop `scanner.py`, `tracker.py` and the `rabbit` folder.
   2. Add file > Create new file. Type the name `.github/workflows/scan.yml`. Each `/` makes a folder. Paste the file content. Commit.
   3. Repeat for `.github/workflows/track.yml` and `.gitignore`.

## 3. Where to add the webhook
Repository > Settings > Secrets and variables > Actions > New repository secret.
- Name: `DISCORD_WEBHOOK_URL`
- Secret: the URL you copied.

## 4. Allow the bot to save the CSV
Repository > Settings > Actions > General > Workflow permissions > **Read and write permissions** > Save.

## 5. Test
1. Actions tab > `scan` > Run workflow.
2. Actions tab > `track` > Run workflow.
3. Check the Discord channel. Check `trade_log.csv` in the repository.

`scan` finds no row if no coin passes the filters. This is normal. `track` settles only rows older than 24 hours.

## 6. Schedules
No action needed. After the push, `scan` runs every 30 minutes and `track` runs daily at 17:00 UTC.

## Where to change settings
- Filter limits, age, market cap, target, stop: `V1_Git/rabbit/config.py` (and the same file in `V1/rabbit/`).
- Schedule times: `cron` line in `V1_Git/.github/workflows/scan.yml` and `track.yml`.
