# ymplaylist

Export Yandex Music playlists to `.m3u` (track metadata and URLs only — no audio download).

## Setup

Requires [Conda](https://docs.conda.io/) (Anaconda or Miniconda).

```bash
# Create the environment from the definition
conda env create -f environment.yml

# Activate it
conda activate ymplaylist
```

If the env already exists and you need to refresh dependencies:

```bash
conda env update -f environment.yml --prune
```

### Pip-only alternative

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

### 1. Get an OAuth token

```bash
conda activate ymplaylist
python get_yandex_token.py -o token.json
```

Open the printed URL, enter the device code, then wait for the script to finish. The access token is printed and optionally saved to JSON.

### 2. Export a playlist to M3U

```bash
python export_yandex_playlist_m3u.py \
  --token "$(python -c 'import json; print(json.load(open("token.json"))["access_token"])')" \
  --playlist "https://music.yandex.ru/users/<owner>/playlists/<kind>" \
  -o playlist.m3u
```

You can also pass a playlist id as `<owner>/<kind>` instead of a full URL.

| Flag | Description |
|------|-------------|
| `--token` | Yandex Music OAuth access token (required) |
| `--playlist` | Playlist URL or `<owner>/<kind>` (required) |
| `-o` / `--output` | Output `.m3u` path (default: `playlist.m3u`) |
| `--include-unavailable` | Keep tracks marked unavailable |

## Project layout

| Path | Purpose |
|------|---------|
| `get_yandex_token.py` | Device-code OAuth login; optional JSON save |
| `export_yandex_playlist_m3u.py` | Playlist → M3U exporter |
| `environment.yml` | Conda environment definition |
| `requirements.txt` | Pip dependencies |

## Security

Token files (`token.json`, `token_*.json`, etc.) contain credentials. They are listed in `.gitignore` and must not be committed.
