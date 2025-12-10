# Spotify Playlist Downloader (Parallel yt-dlp)

Python script to fetch all tracks from a Spotify playlist (no 100-track cap) and download audio via yt-dlp in parallel batches. Uses Spotify client-credentials; no user login required.

## Features
- Handles playlists of any size (paginates 100 at a time).
- Parallel batches of yt-dlp processes (`PARALLEL_JOBS` configurable).
- Skips already-downloaded items via `downloads_archive.txt`.
- UTF-8 safe temp files for non-ASCII titles.

## Requirements
- Python 3.8+
- Dependencies: `spotipy`, `yt-dlp`
- Spotify app with `Client ID` and `Client Secret` (Web API). Add a redirect URI like `http://localhost:8080/callback` in the Spotify dashboard (not used for client credentials but required by Spotify).

## Setup
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install spotipy yt-dlp
```

## Configure credentials (per session)
```powershell
$env:SPOTIFY_CLIENT_ID="<your_client_id>"
$env:SPOTIFY_CLIENT_SECRET="<your_client_secret>"
```

## Run
```powershell
& ".\.venv\Scripts\python.exe" download_playlist.py
```
- Downloads go to `downloads/`.
- Archive file: `downloads_archive.txt` prevents re-downloads.

## Customization
- Playlist: change `PLAYLIST_URL` in `download_playlist.py`.
- Parallelism: adjust `PARALLEL_JOBS` (defaults to 4 processes).
- yt-dlp options: edit `YDL_OPTS` (e.g., add `--match-filter "duration < 600"`).

## Execution Flow
1. Load `SPOTIFY_CLIENT_ID/SECRET`; exit if missing.
2. Create Spotify client (client credentials).
3. Page through playlist items until all tracks collected.
4. Build ytsearch queries (`ytsearch1:{artist} - {title}`).
5. Split queries into `PARALLEL_JOBS` batches and write UTF-8 temp files.
6. Run one yt-dlp process per batch (parallel), extracting best audio to mp3, skipping items in `downloads_archive.txt`, with concurrent fragments per video.
7. Report batch errors if any.

## Notes
- "No supported JavaScript runtime" warnings from yt-dlp are expected; to reduce them, install Node.js or configure a JS runtime.
- If you move files out of `downloads/`, keep `downloads_archive.txt` alongside to avoid re-downloads; or delete the archive to force re-download.

## Safety
- Do not hardcode secrets. Use environment variables as shown above.
