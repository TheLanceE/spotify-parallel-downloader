import math
import os
import sys
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed

import spotipy
from spotipy.oauth2 import SpotifyClientCredentials

PLAYLIST_URL = "https://open.spotify.com/playlist/7xKSCcVONHdTrA1WtQdl9d"
OUT_DIR = "downloads"
YDL_FORMAT = "bestaudio/best"
ARCHIVE_PATH = "downloads_archive.txt"
PARALLEL_JOBS = 4  # number of parallel yt-dlp processes
YDL_OPTS = [
    "-f",
    YDL_FORMAT,
    "-x",
    "--audio-format",
    "mp3",
    "-o",
    "%(title)s.%(ext)s",
    "--download-archive",
    ARCHIVE_PATH,
    "--concurrent-fragments",
    "4",
]


def main():
    cid = os.getenv("SPOTIFY_CLIENT_ID")
    secret = os.getenv("SPOTIFY_CLIENT_SECRET")
    if not cid or not secret:
        sys.exit("Set SPOTIFY_CLIENT_ID and SPOTIFY_CLIENT_SECRET")

    sp = spotipy.Spotify(client_credentials_manager=SpotifyClientCredentials(cid, secret))

    # fetch all tracks (paging >100 handled)
    tracks = []
    pl = sp.playlist(PLAYLIST_URL)
    total = pl["tracks"]["total"]
    offset = 0
    while offset < total:
        page = sp.playlist_items(PLAYLIST_URL, offset=offset, limit=100)
        tracks.extend(page["items"])
        offset += len(page["items"])
    print(f"Found {len(tracks)} tracks")

    os.makedirs(OUT_DIR, exist_ok=True)

    # build the full list of search queries
    queries = []
    for item in tracks:
        t = item.get("track")
        if not t:
            continue
        artist = ", ".join(a["name"] for a in t.get("artists", []))
        title = t.get("name", "Unknown")
        queries.append(f"ytsearch1:{artist} - {title}")

    if not queries:
        print("No queries to process.")
        return

    chunk_size = max(1, math.ceil(len(queries) / PARALLEL_JOBS))
    batches = [queries[i : i + chunk_size] for i in range(0, len(queries), chunk_size)]

    def run_batch(batch_queries, batch_idx):
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", delete=False, suffix=f"_batch{batch_idx}.txt"
        ) as f:
            for q in batch_queries:
                f.write(q + "\n")
            path = f.name
        cmd = ["yt-dlp", *YDL_OPTS, "-a", path, "-P", OUT_DIR]
        print(f"Batch {batch_idx+1}/{len(batches)}: running {' '.join(cmd)}")
        subprocess.run(cmd, check=True)

    errors = []
    with ThreadPoolExecutor(max_workers=PARALLEL_JOBS) as executor:
        futures = {executor.submit(run_batch, batch, idx): idx for idx, batch in enumerate(batches)}
        for future in as_completed(futures):
            idx = futures[future]
            try:
                future.result()
            except Exception as exc:  # pylint: disable=broad-except
                errors.append((idx, exc))

    if errors:
        print("Some batches failed:")
        for idx, exc in errors:
            print(f"  Batch {idx+1}: {exc}")
    else:
        print("All batches completed")


if __name__ == "__main__":
    main()
