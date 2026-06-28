"""
Instagram Reel Downloader -- Web Service (Flask).

Setup:
    pip install flask yt-dlp
    # also need ffmpeg installed (brew install ffmpeg)

Run:
    python reel_web_service.py
Then open http://localhost:5000 in a browser (or from your phone using the
Mac's LAN IP, e.g. http://192.168.1.50:5000).

Endpoints:
    GET  /              -> simple HTML form
    POST /download      -> downloads the reel and returns the mp4 file
    GET  /api/download  -> ?url=...  same, as a plain API call
"""

import os
import uuid

import yt_dlp
from flask import Flask, request, send_file, render_template_string, jsonify

app = Flask(__name__)

DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# --- Authentication (Instagram requires login for most reels) ---
# Option A: read cookies from your logged-in browser on this Mac.
#   "chrome", "safari", "firefox", "brave", "edge", "opera"  -- or None to skip.
COOKIES_FROM_BROWSER = "brave"

# Option B (fallback): a manually exported cookies.txt file; None to disable.
COOKIES_FILE = "cookies.txt"

PAGE = """
<!doctype html>
<title>Reel Downloader</title>
<style>
  body { font-family: system-ui, sans-serif; max-width: 480px; margin: 60px auto; padding: 0 16px; }
  input { width: 100%; padding: 12px; font-size: 16px; box-sizing: border-box; }
  button { margin-top: 12px; padding: 12px 20px; font-size: 16px; cursor: pointer; }
  .err { color: #c0392b; margin-top: 16px; }
</style>
<h2>Instagram Reel Downloader</h2>
<form action="/download" method="post">
  <input name="url" placeholder="Paste reel URL" required autofocus>
  <button type="submit">Download</button>
</form>
{% if error %}<p class="err">{{ error }}</p>{% endif %}
"""


def fetch_reel(url):
    """Download a reel, return the saved file path. Raises on failure."""
    out_template = os.path.join(DOWNLOAD_DIR, f"{uuid.uuid4().hex}.%(ext)s")
    ydl_opts = {
        "format": "bestvideo+bestaudio/best",
        "merge_output_format": "mp4",
        "outtmpl": out_template,
        "noplaylist": True,
        "quiet": True,
    }
    if COOKIES_FROM_BROWSER:
        ydl_opts["cookiesfrombrowser"] = (COOKIES_FROM_BROWSER,)
    elif COOKIES_FILE and os.path.exists(COOKIES_FILE):
        ydl_opts["cookiefile"] = COOKIES_FILE

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        return ydl.prepare_filename(info)


@app.route("/")
def index():
    return render_template_string(PAGE, error=None)


@app.route("/download", methods=["POST"])
def download():
    url = (request.form.get("url") or "").strip()
    if not url:
        return render_template_string(PAGE, error="Please enter a URL.")
    try:
        path = fetch_reel(url)
        # send the file to the browser as a download
        return send_file(path, as_attachment=True)
    except Exception as e:
        return render_template_string(PAGE, error=f"Failed: {e}")


@app.route("/api/download")
def api_download():
    url = (request.args.get("url") or "").strip()
    if not url:
        return jsonify({"error": "missing url parameter"}), 400
    try:
        path = fetch_reel(url)
        return send_file(path, as_attachment=True)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    # host=0.0.0.0 makes it reachable from your phone on the same Wi-Fi
    app.run(host="0.0.0.0", port=8000, debug=True)
