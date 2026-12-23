#!/usr/bin/env python3
"""lossless: any YouTube, YouTube Music or Spotify link (or a song name) to a 24-bit FLAC.

  python lossless.py <link or "song name"> [--out DIR] [--playlist] [--cookies BROWSER]

YouTube links go through yt-dlp. Spotify links and song names go through spotDL,
which reads Spotify's tags and downloads the same recording from YouTube Music.
Either way the best stream is decoded once into FLAC. Nothing is re-encoded.
"""
import argparse
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

FLAC_ARGS = "-sample_fmt s32 -bits_per_raw_sample 24 -compression_level 8"
YT_FORMAT = "774/ba[acodec=opus]/ba"  # Premium 256k Opus > best Opus > best anything

YOUTUBE = re.compile(r"^https?://(www\.|m\.|music\.)?(youtube\.com|youtu\.be)/", re.I)
SPOTIFY = re.compile(r"^https?://open\.spotify\.com/(intl-[a-z]+/)?(track|album|playlist|artist)/", re.I)


def fail(msg):
    print(f"\n  x  {msg}\n", file=sys.stderr)
    sys.exit(1)


def tool(module, exe):
    """Prefer the Python module (same interpreter), fall back to a binary on PATH."""
    if importlib.util.find_spec(module):
        return [sys.executable, "-m", module]
    if shutil.which(exe):
        return [exe]
    return None


def check_ffmpeg():
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        fail("ffmpeg is not installed. Get it from https://ffmpeg.org/download.html "
             "(Windows: winget install Gyan.FFmpeg, macOS: brew install ffmpeg).")


def youtube_cmd(url, out, playlist, cookies):
    ytdlp = tool("yt_dlp", "yt-dlp") or fail("yt-dlp is not installed. Run: pip install -U yt-dlp")
    name = "%(playlist_title)s/%(playlist_index)02d - %(title)s.%(ext)s" if playlist else "%(title)s.%(ext)s"
    cmd = ytdlp + [
        "--no-update", "--yes-playlist" if playlist else "--no-playlist",
        "-f", YT_FORMAT, "-x", "--audio-format", "flac",
        "--postprocessor-args", f"ExtractAudio:-c:a flac {FLAC_ARGS}",
        "--embed-thumbnail", "--embed-metadata", "--no-mtime",
        "-o", str(out / name),
    ]
    if cookies:
        cmd += ["--cookies-from-browser", cookies]
    return cmd + [url]


def spotdl_cmd(query, out, is_list):
    spotdl = tool("spotdl", "spotdl") or fail("spotDL is not installed. Run: pip install -U spotdl")
    name = "{list-name}/{list-position} - {artists} - {title}.{output-ext}" if is_list else "{artists} - {title}.{output-ext}"
    return spotdl + [
        "download", query, "--format", "flac", "--bitrate", "disable",
        "--ffmpeg-args", FLAC_ARGS, "--output", str(out / name), "--overwrite", "skip",
    ]


def probe(path):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)],
        capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        data = json.loads(r.stdout)
    except json.JSONDecodeError:
        return None
    audio = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), {})
    art = any(s.get("codec_type") == "video" for s in data.get("streams", []))
    fmt = data.get("format", {})
    return {
        "codec": audio.get("codec_name", "?"),
        "bits": audio.get("bits_per_raw_sample", "?"),
        "rate": int(audio.get("sample_rate", 0) or 0),
        "secs": float(fmt.get("duration", 0) or 0),
        "mb": int(fmt.get("size", 0) or 0) / 1_048_576,
        "art": art,
    }


def main():
    ap = argparse.ArgumentParser(
        prog="lossless",
        description="Any YouTube, YouTube Music or Spotify link (or a song name) to a 24-bit FLAC.")
    ap.add_argument("source", nargs="+", help='a link, or a song name like "wyd plaqueboymax"')
    ap.add_argument("-o", "--out", default=str(Path.home() / "Downloads"), help="output folder (default: Downloads)")
    ap.add_argument("-p", "--playlist", action="store_true", help="YouTube: grab the whole playlist, not just the one track")
    ap.add_argument("-c", "--cookies", metavar="BROWSER",
                    help="YouTube: sign in with a browser's cookies (edge, firefox, chrome). Unlocks 256k Opus with YouTube Music Premium")
    args = ap.parse_args()

    source = " ".join(args.source).strip()
    out = Path(args.out).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    check_ffmpeg()

    if YOUTUBE.match(source):
        kind, cmd = "YouTube", youtube_cmd(source, out, args.playlist, args.cookies)
    elif SPOTIFY.match(source):
        is_list = not re.search(r"/track/", source)
        kind, cmd = "Spotify (matched on YouTube Music)", spotdl_cmd(source, out, is_list)
    elif re.match(r"^https?://", source):
        fail("That link isn't YouTube, YouTube Music or Spotify.")
    else:
        kind, cmd = "search (Spotify tags, YouTube Music audio)", spotdl_cmd(source, out, False)

    print(f"\n  lossless  ->  {kind}\n  saving to   {out}\n")
    started = time.time()
    code = subprocess.call(cmd)

    new = sorted((p for p in out.rglob("*.flac") if p.stat().st_mtime >= started - 2),
                 key=lambda p: p.stat().st_mtime)
    if not new:
        if code == 0:
            print("\n  Nothing new: the file is probably already in the folder (existing files are skipped).\n")
            return
        fail("Download failed. Try `pip install -U yt-dlp spotdl` and run it again.")

    print()
    for p in new:
        info = probe(p)
        if not info:
            print(f"  ?  {p.name}  (could not read the file)")
            continue
        m, s = divmod(round(info["secs"]), 60)
        art = "cover art" if info["art"] else "no cover art"
        print(f"  ok  {p.relative_to(out)}")
        print(f"      {info['codec'].upper()} {info['bits']}-bit / {info['rate'] / 1000:g} kHz  |  {m}:{s:02d}  |  {info['mb']:.1f} MB  |  {art}")
    print()


if __name__ == "__main__":
    main()
