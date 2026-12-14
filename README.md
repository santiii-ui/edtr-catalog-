# edtr. catalog

The list of trending transitions and filters that the edtr. app reads about once a day
(from `https://raw.githubusercontent.com/santiii-ui/edtr-catalog-/main/catalog.json`).

- `pool.json` – every recipe. Add or edit items here (plain JSON). Recipes are data only:
  built from the app's own building blocks, so new ones appear without an app update.
- `catalog.json` – generated. Don't edit by hand.
- A free GitHub Actions job runs every Monday: it checks `pool.json` (ids, value ranges,
  allowed FFmpeg transitions, LUT licences CC0/MIT/Apache/CC-BY + sha256) and rotates the
  "Trending" and "New" picks, so the app changes weekly with no one touching it.
- No fonts are hosted here: the app gets OFL/Apache fonts straight from Google Fonts.
