# Instagram Reel Downloader — Web Service

A small Flask web service that downloads Instagram reels using
[`yt-dlp`](https://github.com/yt-dlp/yt-dlp). Open it in a browser, paste a reel
URL, and get the `.mp4` back. Works from your phone too, as long as the phone is
on the same Wi-Fi as the machine running it.

---

## Features

- 🌐 Simple web page with a URL box
- 🔌 Plain API endpoint (`/api/download?url=...`) for Shortcuts/scripts
- 🍪 Authenticates with your logged-in browser cookies (Instagram now requires
  login for most reels)
- 📱 Reachable from your iPhone on the same network

---

## Requirements

- Python 3.8+
- [`ffmpeg`](https://ffmpeg.org/) on your PATH (used to merge video + audio)
- A browser logged into Instagram (for cookie auth)

Install the Python dependencies:

```bash
pip install flask yt-dlp
```

Install ffmpeg (macOS):

```bash
brew install ffmpeg
```

---

## Usage

```bash
python reel_web_service.py
```

Then open **http://localhost:8000** in your browser, paste a reel URL, and click
**Download**.

### From your iPhone (same Wi-Fi)

1. Find your computer's local IP:
   ```bash
   ipconfig getifaddr en0
   ```
2. On the phone's browser, visit `http://<that-ip>:8000`
3. Paste a reel URL → save the downloaded file to Files or Photos.

---

## Endpoints

| Method | Path             | Description                                  |
|--------|------------------|----------------------------------------------|
| GET    | `/`              | HTML form                                    |
| POST   | `/download`      | Downloads the reel and returns the mp4 file  |
| GET    | `/api/download`  | `?url=...` — same, as a plain API call       |

Example API call:

```bash
curl -L "http://localhost:8000/api/download?url=REEL_URL" -o reel.mp4
```

---

## Authentication (important)

Instagram returns an **empty media response** for most reels unless the request
is authenticated. The service handles this two ways — configure at the top of
`reel_web_service.py`:

```python
# Option A: read cookies straight from your logged-in browser on this machine.
COOKIES_FROM_BROWSER = "brave"   # "chrome", "safari", "firefox", "edge", ...

# Option B (fallback): a manually exported cookies.txt file.
COOKIES_FILE = "cookies.txt"
```

Tips:
- **Quit Chrome/Brave before downloading** — they lock their cookie database
  while running, which blocks cookie reading. Safari/Firefox don't.
- macOS may prompt for your keychain password the first time (it's decrypting
  the browser cookies). Allow it.
- For Option B, use a "Get cookies.txt LOCALLY" browser extension to export a
  `cookies.txt` and place it next to the script.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `Instagram sent an empty media response` | Update yt-dlp (`pip install -U yt-dlp`), make sure you're logged in, and quit the browser before retrying. |
| `Could not read cookies` | Quit the browser, or switch to a `cookies.txt` file. |
| Merge/format errors | Make sure `ffmpeg` is installed and on your PATH. |
| Reel won't download at all | Open it in a logged-out incognito tab — if Instagram hides it, you need cookie auth (above). |

---

## Notes & responsible use

- `debug=True` and `host=0.0.0.0` are fine for local use. **Turn off debug and
  add a password/token before exposing this beyond your own network** — an open
  downloader endpoint can be abused.
- Only download content you own or have permission to use. Bulk-scraping other
  people's content may violate Instagram's Terms of Service.
