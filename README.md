# The Leader's Drive

A lifelong listening path for leaders. Hand-picked podcast episodes and short talks, arranged in the order you grow, with one small thing to try at work after each step.

**Live:** https://onlytapas.github.io/the-leaders-drive/

## What it is

- **Seven chapters, seventeen steps:** Clarity, Voice, Language, Influence, Ownership, People and Vision. The path starts with the smallest habit, saying things clearly, and ends with sharing your own vision.
- **Listen and watch:** every pick shows the speaker, the show, the exact length and why it is worth your time. Tap it to open the episode in Spotify or the talk in YouTube.
- **Try this:** plain, practical actions to use at work after each step.
- **Night listening:** lighter, story-led conversations, plus one long deep dive.
- **Hidden cards:** quotes from well-known leaders, revealed with a tap.
- Light and dark mode. Works on phones and desktops.

There are no dates, weeks or deadlines. Take each step at your own pace, then start again with bigger rooms.

## Privacy and security

- No backend, no account, no analytics, no cookies and no third-party scripts.
- The only thing stored is in your own browser (`localStorage`): your light/dark choice and which steps you have ticked as done. Nothing leaves your device.
- A strict Content Security Policy allows scripts only from this site, and fonts only from Google Fonts.
- No inline scripts or styles. Every value from the data file is escaped before it is shown.
- External links open in a new tab with `noopener noreferrer`.

## Run it locally

No build step and no dependencies. The page loads its content with `fetch`, so serve the folder rather than opening the file directly:

```
python3 -m http.server 8000 --directory docs     # then open http://localhost:8000
```

## Editing the path

All content lives in `docs/assets/data/path.json`:

- **chapters** → **steps** → **items** (what to listen to or watch) and **actions** (what to try). Wrap words in `**double asterisks**` to make them bold in an action.
- **night**: night-listening picks.
- **quotes**: the hidden cards.

Each item is either `"type": "spotify"` with the 22-character episode id from its `open.spotify.com/episode/…` link, or `"type": "youtube"` with the 11-character video id. Durations are `m:ss`, or `h:mm:ss` for long episodes.

The page always re-checks `path.json` with the server, so content changes appear straight away. When you change the CSS or JavaScript, bump the `?v=` number on its link in `index.html` so phones load the new file.

After changing any episode, check every link still opens the right episode (needs internet):

```
python3 scripts/check_links.py
```

## Test

```
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest
ruff check . && ruff format --check .      # lint and formatting
```

GitHub Actions runs the lint, formatting, JavaScript syntax check, JSON check and tests on every push (`.github/workflows/tests.yml`).

The tests check that:

- every chapter and step is complete, every Spotify and YouTube id and duration is well formed, and no episode appears twice.
- the path opens with a short, easy listen, and the copy is evergreen (no dates or weeks).
- nothing private is committed (no keys, tokens, email addresses or home-folder paths).
- the page has a strict Content Security Policy, no inline scripts, styles or handlers, and safe external links.
- when Google Chrome is installed, the site loads in headless Chrome on desktop and phone widths with every step rendered, no broken anchors and no sideways scrolling.

## Files

| Path | Purpose |
| --- | --- |
| `docs/index.html` | Page structure (served by GitHub Pages from `docs/`) |
| `docs/assets/css/style.css` | Sage theme, light and dark, phone layout |
| `docs/assets/js/theme.js` | Applies the saved theme before the page paints |
| `docs/assets/js/app.js` | Renders the path from the data file, theme toggle, step ticks, flip cards |
| `docs/assets/data/path.json` | All chapters, steps, episodes, actions and quotes |
| `scripts/check_links.py` | Checks every episode link still opens the right episode |
| `tests/` | Content, privacy and site tests (pytest) |
| `.github/workflows/tests.yml` | Runs lint and tests on every push |
