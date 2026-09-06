# 10,000 Beer Challenge Dashboard

Static GitHub Pages dashboard. Python processes a full WhatsApp export into `data/beer_data.json`; the browser reads that JSON.

## Nicknames
Edit `config/names.json`: the key is the exact WhatsApp sender and the value is the dashboard display name. For example:

```json
{
  "You": "Charlie",
  "+44 7453 XXXX": "Fred"
}
```

Unmapped senders fall back to their WhatsApp name. After changing names, rebuild the JSON.

## Rebuilding
A full-history WhatsApp export is the source of truth. The builder does **not** read or accumulate from an existing JSON file. It is therefore safe to delete `data/beer_data.json` and rebuild from a complete export.

```bash
python scripts/build_data.py chat.txt
```

Do not commit the raw `chat.txt` to a public repository; it is ignored by `.gitignore`.

## GitHub Pages
Commit/push `index.html`, `data/beer_data.json`, `config/names.json`, and `scripts/`. Configure GitHub Pages to serve the repository root (or the selected branch/folder containing `index.html`).
