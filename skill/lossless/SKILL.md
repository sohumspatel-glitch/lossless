---
name: lossless
description: Download any YouTube, YouTube Music or Spotify link (track, album or playlist), or a song name, as a lossless FLAC (24-bit, 48 kHz) built from the best audio stream YouTube serves, with cover art and tags embedded, saved to Downloads. Spotify links and song names are matched to the same recording on YouTube Music via spotDL (Spotify audio itself is DRM-protected and never ripped). Use when the user types "/lossless <url or song>", or asks for a song "in lossless", "as FLAC", "max quality audio", "best quality music file", or "no quality loss".
---

# /lossless: any link or song name to a lossless FLAC

Takes a YouTube / YouTube Music / Spotify link or a song name, pulls the highest-quality audio stream available, and decodes it straight into a 24-bit 48 kHz FLAC with cover art and tags. Lands in `~/Downloads`.

Needs: `yt-dlp`, `spotdl` (`pip install -U yt-dlp spotdl`) and `ffmpeg` on PATH.

## What "lossless" means here (say this once, briefly, on first use)

YouTube never stores lossless audio. Its best stream is Opus at about 130 to 160 kbps (format 251), or 256 kbps Opus (format 774) for YouTube Music Premium accounts. This skill takes that best stream and decodes it into FLAC with zero further loss: no second lossy encode like an MP3 conversion adds. The FLAC holds the best audio YouTube has, in a lossless container that edits, re-exports and imports into a DAW without degrading. It cannot add detail YouTube never sent, so never claim CD or studio quality.

## Route the input

| Input | Path |
|---|---|
| `youtube.com/watch`, `youtu.be/`, `music.youtube.com/watch`, `youtube.com/shorts/` | YouTube (yt-dlp) |
| `open.spotify.com/track`, `/album`, `/playlist` | Spotify (spotDL) |
| Plain words, like `wyd by plaqueboymax` | Song name (spotDL search) |
| Nothing given | Ask: "Drop the link or the song name." Never guess one |

## Spotify links and song names (spotDL)

Spotify audio is DRM-protected; never try to capture or decrypt it. spotDL reads the Spotify metadata, finds the same recording on YouTube Music, and downloads that. Tags (artist, title, album, track number, cover art) come from Spotify.

For a song name, check the match first so the wrong song is never downloaded:

```bash
cd ~/Downloads && python -m spotdl save "__SONG NAME__" --save-file .lossless-check.spotdl 2>&1 | tail -1 && python -c "import json;d=json.load(open('.lossless-check.spotdl'));print(d[0]['artist'],'-',d[0]['name'],'|',d[0]['url'])"; rm -f .lossless-check.spotdl
```

If the artist and title are right, download that Spotify URL. If not, search YouTube instead (`yt-dlp --no-update "ytsearch3:__SONG NAME__" --print "%(title)s | %(channel)s | %(webpage_url)s"`), pick the official upload, and use the YouTube path. If neither matches, ask for the artist or a link.

```bash
cd ~/Downloads && timeout 900 python -m spotdl download "__SPOTIFY_URL__" \
  --format flac --bitrate disable \
  --ffmpeg-args "-sample_fmt s32 -bits_per_raw_sample 24 -compression_level 8" \
  --output "{artists} - {title}.{output-ext}" --overwrite skip 2>&1 | tail -6
```

- Albums and playlists: change `--output` to `"{list-name}/{list-position} - {artists} - {title}.{output-ext}"` so they land in their own folder. Raise the timeout (about 30 s per track).
- spotDL prints the YouTube Music link it matched. If the match looks wrong (a live, sped-up or cover version), re-run the YouTube path on the correct YouTube Music link.
- Spotify rate limit (429): wait a minute and retry. Add `--user-auth` only if the user agrees to sign in.

## YouTube links (yt-dlp)

If the URL has `&list=` and the user did not say "whole playlist" or "album", download only the single track (`--no-playlist`, below). For the whole playlist, drop `--no-playlist` and use `-o "%(playlist_title)s/%(playlist_index)02d - %(title)s.%(ext)s"`.

```bash
cd ~/Downloads && yt-dlp --no-update --no-playlist \
  -f "774/ba[acodec=opus]/ba" \
  -x --audio-format flac \
  --postprocessor-args "ExtractAudio:-c:a flac -sample_fmt s32 -bits_per_raw_sample 24 -compression_level 8" \
  --embed-thumbnail --embed-metadata --no-mtime \
  -o "%(title)s.%(ext)s" \
  --print after_move:filepath \
  "__URL__" 2>&1 | tail -3
```

| Piece | Why |
|---|---|
| `-f "774/ba[acodec=opus]/ba"` | 774 = Premium 256k Opus if the account gets it; else best Opus (251); else best audio of any kind |
| `-x --audio-format flac` | Decode the stream once into FLAC. No lossy re-encode anywhere |
| `-sample_fmt s32 -bits_per_raw_sample 24` | 24-bit output so the decoder's high-precision output isn't rounded to 16-bit. Opus is 48 kHz natively, so no resampling happens |
| `-compression_level 8` | Smallest FLAC; compression level never affects audio |
| `--embed-thumbnail --embed-metadata` | Cover art + title/artist/album tags (YouTube Music links give the cleanest tags) |
| `--no-mtime` | File sorts to the top of Downloads |

Premium 256k: format 774 only appears when yt-dlp is signed in as a YouTube Music Premium account. If the user has Premium, add `--cookies-from-browser edge` (or `firefox`). Chrome on Windows often fails to export cookies while it is open.

## Verify and report

```bash
ffprobe -v error -show_entries stream=codec_name,sample_rate,bits_per_raw_sample:format=duration,size:format_tags=title,artist -of default=nw=1 "<path>"
```

Report in one or two lines: path, duration, size, `FLAC 24-bit / 48 kHz`, and whether cover art embedded.

## Errors

| Symptom | Fix |
|---|---|
| `Sign in to confirm you're not a bot` / age-restricted | Re-run with `--cookies-from-browser edge` |
| `Requested format is not available` | `pip install -U yt-dlp`, or re-run with `-f ba` |
| Extraction errors that say "please report this issue" | `pip install -U yt-dlp spotdl`, then retry |
| Thumbnail embed fails | The FLAC is still fine; report it without cover art |

## Do not

- Do not convert to MP3/AAC/M4A in this skill; that is a different request.
- Do not upsample to 96/192 kHz or call the result "hi-res". It adds file size and nothing else.
- Do not keep the intermediate .webm/.opus unless asked (yt-dlp deletes it by default).
