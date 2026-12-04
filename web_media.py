"""
web_media.py — Topic-related web image and video fetcher with local disk cache.

Uses public, no-key APIs (Wikimedia Commons & Openverse) with optional yt-dlp
fallback for short video clips, caching results under E:/Ez_peter/cache/web_media.
"""

import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse

import requests

DEFAULT_CACHE_DIR = Path("E:/Ez_peter/cache/web_media")
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; EzPeterVideoFactory/1.0; +https://github.com)"}
STOPWORDS = {
    "the", "and", "for", "with", "your", "that", "this", "from", "into", "what",
    "when", "where", "how", "why", "who", "you", "are", "was", "were", "have",
    "has", "had", "just", "now", "all", "one", "two", "three", "four", "step",
    "click", "open", "press", "turn", "make", "free", "windows", "pc", "settings",
    "boost", "fast", "slow", "best", "fix", "hack", "secret", "hidden", "trick",
}


def extract_topic_query(scene: dict) -> str:
    """Derive a concise search query from scene fields when web_query is omitted."""
    if scene.get("web_query"):
        return str(scene["web_query"]).strip()
    if scene.get("web_video_query"):
        return str(scene["web_video_query"]).strip()
    raw = " ".join([
        str(scene.get("scene_title", "")),
        " ".join(scene.get("breadcrumbs", [])[:2]),
    ])
    seen, tokens = set(), []
    for tok in re.findall(r"[A-Za-z0-9-]+", raw):
        low = tok.lower()
        if len(tok) > 2 and low not in STOPWORDS and low not in seen:
            seen.add(low)
            tokens.append(tok)
    return " ".join(tokens[:2]) or "computer technology"


def _cache_key(kind: str, query: str, extra: str = "") -> str:
    digest = hashlib.sha1(f"{kind}:{query.lower().strip()}:{extra}".encode("utf-8")).hexdigest()[:12]
    slug = re.sub(r"[^a-z0-9]+", "_", query.lower()).strip("_")[:32] or "media"
    return f"{kind}_{slug}_{digest}"


def _wikimedia_images(query: str) -> list[str]:
    resp = requests.get(
        "https://commons.wikimedia.org/w/api.php",
        params={
            "action": "query",
            "generator": "search",
            "gsrsearch": query,
            "gsrnamespace": 6,
            "gsrlimit": 8,
            "prop": "imageinfo",
            "iiprop": "url|mime|size",
            "iiurlwidth": 1280,
            "format": "json",
        },
        headers=HEADERS,
        timeout=12,
    )
    if not resp.ok:
        return []
    pages = (resp.json().get("query") or {}).get("pages", {}).values()
    urls = []
    for page in sorted(pages, key=lambda p: p.get("index", 999)):
        info = (page.get("imageinfo") or [{}])[0]
        mime = info.get("mime", "")
        width = int(info.get("width") or 0)
        if mime in ("image/jpeg", "image/png", "image/webp") and width >= 500:
            url = info.get("thumburl") or info.get("url")
            if url:
                urls.append(url)
    return urls


def _openverse_images(query: str) -> list[str]:
    resp = requests.get(
        "https://api.openverse.org/v1/images/",
        params={"q": query, "page_size": 6},
        headers=HEADERS,
        timeout=12,
    )
    if not resp.ok:
        return []
    urls = []
    for item in resp.json().get("results", []):
        url = item.get("url")
        if url and urlparse(url).scheme in ("http", "https"):
            urls.append(url)
    return urls


def fetch_web_image(query: str, cache_dir: Path = DEFAULT_CACHE_DIR) -> dict | None:
    """Download and cache a topic-related web image; returns metadata dict or None."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    key = _cache_key("img", query)
    meta_path = cache_dir / f"{key}.json"
    if meta_path.exists():
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        if Path(meta["path"]).exists():
            return meta

    words = query.split()
    subqueries = [query]
    if len(words) > 2:
        subqueries.append(" ".join(words[:2]))
    if len(words) > 1:
        subqueries.append(words[0])

    candidates = []
    for sq in subqueries:
        try:
            candidates.extend(_wikimedia_images(sq))
        except Exception:
            pass
        if not candidates:
            try:
                candidates.extend(_openverse_images(sq))
            except Exception:
                pass
        if candidates:
            break

    for url in candidates:
        try:
            r = requests.get(url, headers=HEADERS, timeout=15)
            if not r.ok or len(r.content) < 8000:
                continue
            ctype = r.headers.get("content-type", "").lower()
            ext = ".png" if "png" in ctype else ".webp" if "webp" in ctype else ".jpg"
            out_path = cache_dir / f"{key}{ext}"
            out_path.write_bytes(r.content)
            meta = {"type": "image", "query": query, "path": str(out_path.resolve()), "uri": out_path.resolve().as_uri()}
            meta_path.write_text(json.dumps(meta), encoding="utf-8")
            return meta
        except Exception:
            continue
    return None


def _wikimedia_videos(query: str) -> list[str]:
    resp = requests.get(
        "https://commons.wikimedia.org/w/api.php",
        params={
            "action": "query",
            "generator": "search",
            "gsrsearch": f"filetype:video {query}",
            "gsrnamespace": 6,
            "gsrlimit": 6,
            "prop": "imageinfo",
            "iiprop": "url|mime|size",
            "format": "json",
        },
        headers=HEADERS,
        timeout=12,
    )
    if not resp.ok:
        return []
    pages = (resp.json().get("query") or {}).get("pages", {}).values()
    urls = []
    for page in sorted(pages, key=lambda p: p.get("index", 999)):
        info = (page.get("imageinfo") or [{}])[0]
        mime = info.get("mime", "")
        if mime.startswith("video/") or mime == "application/ogg":
            if info.get("url"):
                urls.append(info["url"])
    return urls


def fetch_web_video(query: str, cache_dir: Path = DEFAULT_CACHE_DIR, fps: int = 60, max_sec: float = 6.0) -> dict | None:
    """Fetch a short topic-related web video clip and extract frames for HTML playback."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    key = _cache_key("vid", query, f"fps{fps}")
    frames_dir = cache_dir / key
    meta_path = cache_dir / f"{key}.json"
    if meta_path.exists() and frames_dir.exists():
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        if list(frames_dir.glob("frame_*.jpg")):
            return meta

    raw_video = cache_dir / f"{key}_raw.mp4"
    if not raw_video.exists():
        downloaded = False
        try:
            for url in _wikimedia_videos(query):
                r = requests.get(url, headers=HEADERS, timeout=25, stream=True)
                if r.ok:
                    ext = Path(urlparse(url).path).suffix or ".webm"
                    tmp_dl = cache_dir / f"{key}_dl{ext}"
                    with tmp_dl.open("wb") as fh:
                        for chunk in r.iter_content(chunk_size=65536):
                            fh.write(chunk)
                    subprocess.run([
                        "ffmpeg", "-y", "-t", f"{max_sec:.2f}", "-i", str(tmp_dl),
                        "-vf", "scale=920:-2", "-an", "-c:v", "libx264", "-preset", "veryfast", str(raw_video),
                    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    tmp_dl.unlink(missing_ok=True)
                    downloaded = True
                    break
        except Exception:
            pass

        if not downloaded:
            try:
                tmp_yt = cache_dir / f"{key}_yt.%(ext)s"
                subprocess.run([
                    sys.executable, "-m", "yt_dlp", f"ytsearch1:{query} no copyright",
                    "--no-playlist", "--match-filter", "duration < 240",
                    "--download-sections", f"*0:02-0:{2 + int(max_sec):02d}",
                    "-f", "mp4[height<=720]/best[height<=720]",
                    "-o", str(tmp_yt),
                ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=45)
                found = next(cache_dir.glob(f"{key}_yt.*"), None)
                if found:
                    subprocess.run([
                        "ffmpeg", "-y", "-t", f"{max_sec:.2f}", "-i", str(found),
                        "-vf", "scale=920:-2", "-an", "-c:v", "libx264", "-preset", "veryfast", str(raw_video),
                    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    found.unlink(missing_ok=True)
            except Exception:
                pass

    if not raw_video.exists():
        return None

    shutil.rmtree(frames_dir, ignore_errors=True)
    frames_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run([
        "ffmpeg", "-y", "-t", f"{max_sec:.2f}", "-i", str(raw_video),
        "-r", str(fps), "-q:v", "4", str(frames_dir / "frame_%05d.jpg"),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    total_frames = len(list(frames_dir.glob("frame_*.jpg")))
    if not total_frames:
        return None

    meta = {
        "type": "video",
        "query": query,
        "frames_uri": frames_dir.resolve().as_uri(),
        "total_frames": total_frames,
        "fps": fps,
    }
    meta_path.write_text(json.dumps(meta), encoding="utf-8")
    return meta


def resolve_scene_web_media(scene: dict, cache_dir: Path = DEFAULT_CACHE_DIR, fps: int = 60) -> dict | None:
    """Resolve web image or video for a scene if requested via mode='web' or web_* fields."""
    wants_video = bool(scene.get("web_video_query")) or scene.get("web_type") == "video"
    wants_web = scene.get("mode") == "web" or bool(scene.get("web_query")) or wants_video
    if not wants_web:
        return None

    query = extract_topic_query(scene)
    if wants_video:
        vid = fetch_web_video(query, cache_dir=cache_dir, fps=fps)
        if vid:
            return vid
    return fetch_web_image(query, cache_dir=cache_dir)
