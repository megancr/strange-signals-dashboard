# Strange Signals

A public creator-intelligence dashboard for Strange Thoughts.

## What updates automatically

A GitHub Actions workflow runs every six hours and updates `data.json` from:

- Google Trends UK RSS
- YouTube's official blog feed
- Google News RSS queries restricted to TikTok's official newsroom
- Google News RSS queries restricted to Meta's official newsroom

The dashboard generates rule-based content angles. It does **not** use AI and still requires human editorial review.

## Publish with GitHub Pages

1. Upload all files and folders in this package to the repository root.
2. Open **Settings → Pages**.
3. Under **Build and deployment**, choose **Deploy from a branch**.
4. Select `main` and `/ (root)`, then save.
5. Wait a few minutes.

Your URL will be:

`https://megancr.github.io/strange-signals-dashboard/`

## Run the refresh manually

Open **Actions → Refresh trend dashboard → Run workflow**.

## Notes

- GitHub Actions cron schedules are not guaranteed to run at the exact minute.
- Public feeds can change or temporarily block requests.
- Opportunity scores and post suggestions are editorial heuristics, not measured performance predictions.
