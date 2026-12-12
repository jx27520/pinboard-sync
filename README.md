# Pinboard Sync

**Paste a Pinterest board URL. Keep your inspiration offline.**

A small, local-first Bash/Python wrapper around [gallery-dl](https://github.com/mikf/gallery-dl) for saving Pinterest board images and fetching new Pins on demand. Designed for macOS; Linux may also work but is not tested. No API keys, no cloud account, no background daemon.

## Quick start (macOS)

Requirements: Python 3.10+ with `venv` and `pip`, Bash, internet access. No Homebrew required. Download and unzip this repository, then open Terminal in the project folder (you can type `cd ` and drag the extracted folder into Terminal).

```bash
bash pinboard.sh
```

Paste the full URL of a board you can access, e.g. `https://www.pinterest.com/exampleuser/design-inspiration/`. The first run creates an isolated `.venv` and installs the dependency from PyPI. To use the URL directly:

```bash
bash pinboard.sh 'https://www.pinterest.com/exampleuser/design-inspiration/'
```

Images go to:

```text
~/Desktop/Pinterest Boards/
└── exampleuser/
    └── design-inspiration/
        ├── ... image files ...
        └── .pinboard-archive.sqlite3
```

Repeat the same command whenever you add Pins. The SQLite archive tells gallery-dl to skip previously downloaded items. Each board has its own folder/history by default. Keep that history file: removing an image does not remove its archive record. This is ID-based deduplication, not visual similarity detection; identical pictures saved as different Pins can still appear more than once. No resizing or re-encoding is performed by this wrapper; image quality depends on what Pinterest and gallery-dl provide. Board sections are included; video downloads are disabled and an image-extension filter is used. Existing photos are not actively deleted or overwritten by the wrapper.

## Optional: use your existing Chrome session

Public boards can still require authentication. If you see `NotFoundError`, first verify the full Board URL and confirm you can open it in Chrome. If necessary, explicitly opt in to local Chrome cookie access:

```bash
bash pinboard.sh --chrome 'https://www.pinterest.com/exampleuser/design-inspiration/'
```

This delegates access to gallery-dl, scoped by the supplied Pinterest domain. You may get a macOS Keychain prompt. No account password or cookie export is requested by this wrapper; never share cookies or commit them to Git. Use only your own authorized session. A secret board need not be made public to use an authorized session. Authentication can expire and Pinterest can change or restrict access. Stop if the platform refuses access; do not try to bypass restrictions.

## Advanced options

```bash
bash pinboard.sh --help
bash pinboard.sh --output "$HOME/Desktop/My Board" 'https://www.pinterest.com/exampleuser/design-inspiration/'
```

To reuse an existing download folder and archive, supply both `--output` and `--archive` with the original paths. Keep a separate archive per board unless you explicitly want shared download history. Short `pin.it` links, regional domains, profile pages, individual Pins, and section-only URLs are not accepted by this version; open the full `www.pinterest.com/username/board-name/` URL first. If you rename a board or change its URL, explicitly reuse the old output and archive to retain history.

## Tests

```bash
python3 -m unittest discover -s tests -v
bash -n pinboard.sh
```

Unit tests use a mocked downloader; they do not contact Pinterest. The upstream downloader interface is pinned to 1.32.22. Live Pinterest behavior and macOS permissions must be tested on the user's own machine; no guarantee of complete downloads. If the upstream extractor breaks, review and update the dependency pin and test again. A successful exit is not proof that every image was available.

## Responsible use

Only download content you own or have permission to save. Public visibility is not a copyright license. Respect Pinterest's terms, creators' rights, privacy and access limits. This is an independent utility, not affiliated with Pinterest. Do not commit downloaded third-party images or personal browser data to this repository.

## Credits and license

Download engine: [gallery-dl](https://github.com/mikf/gallery-dl) (its own GPL-2.0 license applies to it). This repository contains only the independent wrapper, not the upstream code or binaries. The wrapper is MIT-licensed; see [LICENSE](LICENSE).
