#!/usr/bin/env python3
import argparse
import re
from pathlib import Path
from typing import Iterable
from urllib.parse import urlparse

from yandex_music import Client, Track

PLAYLIST_RE = re.compile(r"playlists/(.+)$")
FETCH_PAGE_SIZE = 50


def parse_playlist_id(value: str) -> str:
    if value.startswith("http://") or value.startswith("https://"):
        parsed_url = urlparse(value)
        match = PLAYLIST_RE.search(parsed_url.path)
        if not match:
            raise ValueError(
                "Could not parse playlist id from URL. Expected .../playlists/<owner>/<kind>."
            )
        return match.group(1)
    return value


def full_title(track: Track) -> str:
    title = track.title or ""
    version = getattr(track, "version", None)
    if version:
        return f"{title} ({version})"
    return title


def artist_names(track: Track) -> str:
    artists = getattr(track, "artists", None) or []
    names = [artist.name for artist in artists if getattr(artist, "name", None)]
    return ", ".join(names)


def track_url(track: Track) -> str:
    albums = getattr(track, "albums", None) or []
    if albums:
        album_id = getattr(albums[0], "id", None)
        if album_id:
            return f"https://music.yandex.ru/album/{album_id}/track/{track.id}"
    return f"https://music.yandex.ru/track/{track.id}"


def hydrate_tracks(client: Client, tracks: list) -> Iterable[Track]:
    ids = []
    for item in tracks:
        track_id = getattr(item, "id", None)
        if track_id:
            ids.append(str(track_id))

    for start in range(0, len(ids), FETCH_PAGE_SIZE):
        chunk = ids[start : start + FETCH_PAGE_SIZE]
        yield from client.tracks(chunk)


def export_playlist(
    token: str,
    playlist_id: str,
    output: Path,
    include_unavailable: bool = False,
) -> tuple[int, int]:
    client = Client(token).init()
    playlist = client.playlist(playlist_id)
    if playlist is None:
        raise RuntimeError(f"Playlist '{playlist_id}' was not found.")

    short_tracks = playlist.fetch_tracks()
    written = 0
    skipped = 0

    with output.open("w", encoding="utf-8", newline="\n") as f:
        f.write("#EXTM3U\n")
        for track in hydrate_tracks(client, short_tracks):
            if track is None:
                skipped += 1
                continue
            if not include_unavailable and not getattr(track, "available", False):
                skipped += 1
                continue

            artists = artist_names(track) or "Unknown Artist"
            title = full_title(track) or f"Track {track.id}"
            duration_ms = getattr(track, "duration_ms", None)
            duration_sec = int(duration_ms / 1000) if isinstance(duration_ms, int) else -1

            f.write(f"#EXTINF:{duration_sec},{artists} - {title}\n")
            f.write(track_url(track) + "\n")
            written += 1

    return written, skipped


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Export Yandex Music playlist to M3U without downloading audio."
    )
    parser.add_argument(
        "--token",
        required=True,
        help="Yandex Music OAuth token",
    )
    parser.add_argument(
        "--playlist",
        required=True,
        help="Playlist ID (<owner>/<kind>) or full playlist URL",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("playlist.m3u"),
        help="Output .m3u file path (default: playlist.m3u)",
    )
    parser.add_argument(
        "--include-unavailable",
        action="store_true",
        help="Include tracks marked unavailable in response",
    )
    args = parser.parse_args()

    try:
        playlist_id = parse_playlist_id(args.playlist)
        written, skipped = export_playlist(
            token=args.token,
            playlist_id=playlist_id,
            output=args.output,
            include_unavailable=args.include_unavailable,
        )
    except Exception as exc:
        print(f"Error: {exc}")
        return 1

    print(f"Exported {written} tracks to {args.output}")
    if skipped:
        print(f"Skipped {skipped} tracks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
