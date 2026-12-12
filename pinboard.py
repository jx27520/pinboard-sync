"""A small, local CLI wrapper for gallery-dl's Pinterest extractor."""
import argparse
from pathlib import Path
import re
import shutil
import subprocess
import sys
from urllib.parse import urlsplit


HOSTS = {"pinterest.com", "www.pinterest.com"}
RESERVED = {"pin", "search", "ideas", "explore", "settings", "login", "business", "today", "home", "notifications"}
SLUG = re.compile(r"[A-Za-z0-9_-]{1,150}")


def parse_board(raw):
    """Accept a full board URL; discard sharing query parameters."""
    try:
        url = urlsplit(raw.strip())
        parts = url.path.strip("/").split("/")
        valid = (url.scheme == "https" and url.netloc.lower() in HOSTS
                 and len(parts) == 2 and all(SLUG.fullmatch(p) for p in parts)
                 and parts[0].lower() not in RESERVED)
    except ValueError:
        valid = False
    if not valid:
        raise ValueError("Use a full HTTPS Board URL: https://www.pinterest.com/username/board-name/ (not pin.it, a profile, or a single Pin).")
    owner, board = parts
    return f"https://www.pinterest.com/{owner}/{board}/", owner, board


def build_command(url, output, archive, chrome=False, executable=None):
    command = ([executable] if executable else [sys.executable, "-m", "gallery_dl"]) + ["--config-ignore",
               "-D", str(output), "--download-archive", str(archive),
               "-o", "extractor.pinterest.sections=true",
               "-o", "extractor.pinterest.videos=false",
               "--filter", "extension in ('jpg','jpeg','png','webp','gif','bmp','tif','tiff','avif','heic','heif')",
               "--sleep-request", "1.0", "--sleep", "0.5"]
    if chrome:
        command.extend(["--cookies-from-browser", "chrome/pinterest.com"])
    return command + [url]


def main(argv=None):
    parser = argparse.ArgumentParser(description="Save a Pinterest Board locally; rerun to fetch new images.")
    parser.add_argument("url", nargs="?", help="Full Pinterest Board URL (paste at prompt if omitted)")
    parser.add_argument("--brew", action="store_true", help="Use the gallery-dl executable installed with Homebrew (on PATH)")
    parser.add_argument("--chrome", action="store_true", help="Opt in to using your local Chrome Pinterest session")
    parser.add_argument("--output", type=Path, help="Override the board's local folder")
    parser.add_argument("--archive", type=Path, help="Override download history (use the same file for the same board)")
    args = parser.parse_args(argv)
    executable = None
    if args.brew:
        executable = shutil.which("gallery-dl")
        if not executable:
            parser.error("gallery-dl not found on PATH. Run: brew install gallery-dl")
    try:
        url, owner, board = parse_board(args.url if args.url is not None else input("Paste Pinterest Board URL: "))
    except (ValueError, EOFError) as exc:
        parser.error(str(exc) or "No Board URL supplied.")
    output = (args.output or Path.home() / "Desktop" / "Pinterest Boards" / owner / board).expanduser().resolve()
    archive = (args.archive or output / ".pinboard-archive.sqlite3").expanduser().resolve()
    try:
        output.mkdir(parents=True, exist_ok=True)
        archive.parent.mkdir(parents=True, exist_ok=True)
        if args.chrome:
            print("Using your local Chrome Pinterest session. A macOS Keychain prompt may appear.", flush=True)
        print(f"Board: {url}\nSave to: {output}\nHistory: {archive}", flush=True)
        result = subprocess.run(build_command(url, output, archive, args.chrome, executable), check=False)
    except OSError as exc:
        print(f"Could not start or save: {exc}", file=sys.stderr)
        return 1
    if result.returncode:
        print("Download reported an error. Existing files and history are retained. Check the URL and access; public boards can also require login.", file=sys.stderr)
        return result.returncode if result.returncode > 0 else 1
    print("Run finished. Previously archived items were skipped. Check the folder and downloader output; a successful exit does not prove every Pin was available.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nStopped. Rerun to resume.", file=sys.stderr)
        sys.exit(130)
