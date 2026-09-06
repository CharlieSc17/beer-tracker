# Beer Consumption Tracker — Public Dashboard

This repository hosts the static web pages and dashboard assets for tracking a group of friends progress towards the collective goal of 10,000 beers.

## 📌 Important Notes

* **No Database Storage:** This repository **does not** contain the source database, raw logs, or private credentials. All database management and data aggregation are handled locally.
* **Manual/Automated Updates:** The static HTML, CSS, and data files in this repository are generated locally via a Python script and pushed periodically to trigger a live update.
* **Hosting:** Hosted 24/7 via GitHub Pages.

## 📊 Live Website

View the public analytics dashboard here:  
`https://<your-github-username>.github.io/<repository-name>/`

## Other Notes

### Nicknames
Edit `config/names.json`: the key is the exact WhatsApp sender and the value is the dashboard display name. For example:

```json
{
  "You": "Charlie",
  "+44 7563 786964": "Fred"
}
```

Unmapped senders fall back to their WhatsApp name. After changing names, rebuild the JSON.

### Rebuilding
A full-history WhatsApp export is the source of truth. The builder does **not** read or accumulate from an existing JSON file. It is therefore safe to delete `data/beer_data.json` and rebuild from a complete export.

```bash
python scripts/build_data.py chat.txt
```

Do not commit the raw `chat.txt` to a public repository; it is ignored by `.gitignore`.

### GitHub Pages
Commit/push `index.html`, `data/beer_data.json`, `config/names.json`, and `scripts/`. Configure GitHub Pages to serve the repository root (or the selected branch/folder containing `index.html`).
