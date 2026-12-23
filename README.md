<p align="center">
  <img src="assets/banner.svg" alt="lossless: best audio in, nothing lost out" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/output-FLAC%2024--bit%20%2F%2048%20kHz-C6FF34?style=flat-square&labelColor=0F1114" alt="FLAC 24-bit / 48 kHz">
  <img src="https://img.shields.io/badge/sources-YouTube%20%C2%B7%20YT%20Music%20%C2%B7%20Spotify-38F5B0?style=flat-square&labelColor=0F1114" alt="YouTube, YT Music, Spotify">
  <img src="https://img.shields.io/badge/python-3.9%2B-F3F3EE?style=flat-square&labelColor=0F1114" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/Claude%20Code-skill-F3F3EE?style=flat-square&labelColor=0F1114" alt="Claude Code skill">
  <img src="https://img.shields.io/badge/license-MIT-F3F3EE?style=flat-square&labelColor=0F1114" alt="MIT license">
</p>

<p align="center"><b>Paste a link or type a song name. Get the best-sounding file you can get, with the cover art and tags already in it.</b></p>

---

## What it does

- Takes a **YouTube**, **YouTube Music** or **Spotify** link, or just a **song name**.
- Grabs the highest-quality audio stream available and decodes it **once** into **FLAC**.
- Embeds the **cover art**, **title**, **artist** and **album**, then saves it to your Downloads folder.

<p align="center"><img src="assets/pipeline.svg" alt="Link, then best stream, then decode once, then FLAC" width="100%"></p>

## Quick start

You need **Python 3.9+** and **ffmpeg**.

```bash
git clone https://github.com/sohumspatel-glitch/lossless
cd lossless
pip install -r requirements.txt
```

Install ffmpeg if you don't have it:

| Windows | macOS | Linux |
|---|---|---|
| `winget install Gyan.FFmpeg` | `brew install ffmpeg` | `sudo apt install ffmpeg` |

Then:

```bash
python lossless.py "https://youtu.be/XXXXXXXXXXX"         # a YouTube video
python lossless.py "https://open.spotify.com/track/..."   # a Spotify track, album or playlist
python lossless.py white bone drake                       # a song name
```

<p align="center"><img src="assets/demo.svg" alt="Terminal output from two real runs" width="100%"></p>

## Options

| Flag | What it does |
|---|---|
| `-o, --out DIR` | Save somewhere other than Downloads |
| `-p, --playlist` | YouTube only. Grab the whole playlist instead of the one track you linked |
| `-c, --cookies BROWSER` | YouTube only. Use your browser's login (`edge`, `firefox`, `chrome`). With YouTube Music Premium this unlocks the 256k stream |

Spotify albums and playlists always download in full, into their own folder, numbered in order.

## What you get

| | |
|---|---|
| Format | FLAC, compression level 8 (smallest file, same audio) |
| Bit depth | 24-bit |
| Sample rate | 48 kHz, the source's native rate, so nothing is resampled |
| Cover art | Embedded |
| Tags | Title, artist, album. Spotify links and song names get Spotify's tags, which are the cleanest |
| Size | About 40 to 50 MB for a 3.5 minute song |
| File name | `Artist - Title.flac` (Spotify and search), or the video title (YouTube) |

## Why not just ask Claude Code?

You could type "download this song as FLAC" into Claude Code with no skill installed. It would work something out, but it starts from zero every time, so the result changes from run to run. One time you get an MP3, the next a file that was compressed twice, upsampled, or labelled "hi-res" when it isn't. lossless writes those decisions down once, and every run follows them.

| | Asking Claude Code with no skill | lossless |
|---|---|---|
| Quality | Whatever format it picks that day | Always the best stream (256k Premium first, then 251), decoded once, never compressed again |
| Right song | Downloads the first match it finds | The `/lossless` skill checks the artist and title before downloading, and asks you if they don't match |
| Proof | "Done!" | Reads the finished file and reports format, bit depth, length, size and cover art |
| Honesty | May call it hi-res or studio quality | Says exactly what YouTube can give you, and never upsamples to fake it |
| Spotify | Has to work out how to get a Spotify song each time | Never touches Spotify's DRM audio. Uses Spotify for the tags and YouTube Music for the sound |
| Files | Names and folders vary | `Artist - Title.flac`. Albums and playlists get their own numbered folder |
| Speed and cost | Claude works it out from scratch, using tokens every time | One command. The Python script doesn't need Claude at all |

### The 1-of-1: one box, any source, the same perfect file

Paste a YouTube link, a YouTube Music link or a Spotify link, or just type the song name. lossless works out where it came from, takes the right route, and you end up with the same thing every time: a tagged FLAC with cover art, from the best audio stream available, and a report showing exactly what you got.

The download tools underneath ([yt-dlp](https://github.com/yt-dlp/yt-dlp) and [spotDL](https://github.com/spotDL/spotify-downloader)) each handle one kind of link and leave the quality settings up to you. lossless puts them behind one input, with the quality, matching and naming already set.

## Is it really lossless?

Short answer: **the file is lossless. The source isn't.** Here's the honest version.

| | |
|---|---|
| What YouTube stores | Compressed Opus audio. About 130 to 160 kbps normally (format 251), 256 kbps with YouTube Music Premium (format 774). There's no lossless copy on YouTube to download |
| What this tool does | Takes that best stream and decodes it into FLAC once. No MP3 step, no second round of compression, nothing else thrown away |
| What that means for you | You get every bit of quality YouTube has, in a file that won't lose more when you edit it, load it into a DAW or export it again |
| What it can't do | Add detail that was never sent. It is not CD or studio quality, and upsampling to 96 or 192 kHz would only make the file bigger, so it doesn't |

**Why 24-bit?** The decoder works in high precision. Saving at 16-bit would round that off, so 24-bit keeps all of it.

## How Spotify links work

Spotify's audio is DRM-protected, and this tool **never** touches it. Instead [spotDL](https://github.com/spotDL/spotify-downloader) reads the track's details from Spotify (title, artist, album, cover, track number), finds the same recording on YouTube Music and downloads that. Song names work the same way.

spotDL prints the YouTube Music link it matched. If it ever picks a live, sped-up or cover version, run the tool again with the correct YouTube Music link.

## Use it as a Claude Code skill

This repo also ships as a [Claude Code](https://claude.com/claude-code) skill, so you can just type `/lossless` and a link or song name.

```bash
# macOS / Linux
cp -r skill/lossless ~/.claude/skills/

# Windows (PowerShell)
Copy-Item -Recurse skill\lossless "$HOME\.claude\skills\"
```

Then, in Claude Code:

```
/lossless https://youtu.be/XXXXXXXXXXX
/lossless members only by drake and partynextdoor
```

Claude picks the right path (YouTube or Spotify), downloads, checks the file, and tells you what you got.

## Troubleshooting

| Problem | Fix |
|---|---|
| `Sign in to confirm you're not a bot`, or the video is age-restricted | Add `-c edge` (or `-c firefox`). Chrome on Windows often can't share cookies while it's open |
| `Requested format is not available` | Update: `pip install -U yt-dlp` |
| Any error that says "please report this issue" | Update: `pip install -U yt-dlp spotdl`, then try again |
| Spotify rate limit (`429`) | Wait a minute and run it again |
| `ffmpeg is not installed` | Install it with the table in Quick start, then open a new terminal |
| "Nothing new" | The file is already in the folder. Existing files are skipped, not overwritten |
| Wrong song from a name search | Add the artist, or paste the Spotify or YouTube Music link instead |

## Good to know

- Personal use only. Download music you have the right to download and respect the artists and each platform's terms.
- Built on [yt-dlp](https://github.com/yt-dlp/yt-dlp), [spotDL](https://github.com/spotDL/spotify-downloader) and [ffmpeg](https://ffmpeg.org). All the heavy lifting is theirs.

## License

[MIT](LICENSE)

<p align="center"><img src="assets/logo.svg" alt="lossless" width="56"></p>
