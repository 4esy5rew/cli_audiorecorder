#!/usr/bin/env python3
"""CLI-Audiorekorder fuer Internet-MP3-Streams."""

from __future__ import annotations

import argparse
import pathlib
import sys
import time
import urllib.error
import urllib.request


def _looks_like_html(chunk: bytes) -> bool:
    sample = chunk[:256].lstrip().lower()
    return sample.startswith(b"<!doctype html") or sample.startswith(b"<html")


def _is_likely_audio_response(response: urllib.response.addinfourl, first_chunk: bytes) -> bool:
    content_type = (response.headers.get("Content-Type") or "").lower()
    if content_type.startswith("audio/"):
        return True
    if content_type.startswith("application/octet-stream"):
        return True

    # Manche Streams lassen den richtigen Header einfach weg.
    if response.headers.get("icy-name") or response.headers.get("icy-br"):
        return True

    if _looks_like_html(first_chunk):
        return False

    return not content_type.startswith("text/")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="cli_audiorecorder.py",
        description="Nimmt einen Internet-MP3-Stream fuer eine begrenzte Zeit auf.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )

    parser.add_argument(
        "url",
        nargs="?",
        help="URL des Audio-Streams",
    )
    parser.add_argument(
        "--filename",
        default="myRadio",
        help="Name der Aufnahme",
    )
    parser.add_argument(
        "--duration",
        type=int,
        default=30,
        help="Dauer der Aufnahme in Sekunden",
    )
    parser.add_argument(
        "--blocksize",
        type=int,
        default=64,
        help="Blockgroesse zum Lesen und Schreiben in Bytes",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="Zeigt gespeicherte Streams im aktuellen Verzeichnis an",
    )

    args = parser.parse_args()

    if not args.list and not args.url:
        parser.error("die folgende Angabe fehlt: url")

    if args.duration <= 0:
        parser.error("--duration muss groesser als 0 sein")

    if args.blocksize <= 0:
        parser.error("--blocksize muss groesser als 0 sein")

    return args


def normalize_output_name(filename: str) -> pathlib.Path:
    path = pathlib.Path(filename)
    if path.suffix == "":
        path = path.with_suffix(".mp3")
    return path


def list_saved_streams(directory: pathlib.Path) -> int:
    files = sorted(directory.glob("*.mp3"))
    if not files:
        print("Keine gespeicherten Streams gefunden.")
        return 0

    print("Gespeicherte Streams:")
    for file in files:
        size_kib = file.stat().st_size / 1024
        print(f"- {file.name} ({size_kib:.1f} KiB)")
    return 0


def record_stream(url: str, out_path: pathlib.Path, duration: int, blocksize: int) -> int:
    deadline = time.monotonic() + duration
    bytes_written = 0

    try:
        request = urllib.request.Request(
            url,
            headers={
                "User-Agent": "cli-audiorecorder/1.0",
            },
        )

        with urllib.request.urlopen(request, timeout=10) as response:
            first_chunk = response.read(blocksize)
            if not first_chunk:
                print("Der Stream hat keine Daten geliefert.", file=sys.stderr)
                return 1

            if not _is_likely_audio_response(response, first_chunk):
                content_type = response.headers.get("Content-Type") or "unknown"
                print(
                    "Die Antwort sieht nicht nach einem Audio-Stream aus "
                    f"(Content-Type: {content_type}).",
                    file=sys.stderr,
                )
                return 1

            with out_path.open("wb") as out_file:
                print(f"Nehme auf von: {url}")
                print(f"Speichere in: {out_path}")
                print(f"Dauer: {duration}s, Blockgroesse: {blocksize} Bytes")

                out_file.write(first_chunk)
                bytes_written += len(first_chunk)

                while time.monotonic() < deadline:
                    chunk = response.read(blocksize)
                    if not chunk:
                        break
                    out_file.write(chunk)
                    bytes_written += len(chunk)

    except urllib.error.URLError as exc:
        print(f"Die Stream-URL konnte nicht geoeffnet werden: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"Fehler beim Schreiben der Datei: {exc}", file=sys.stderr)
        return 1

    print(f"Fertig. {bytes_written} Bytes wurden in {out_path} gespeichert.")
    return 0


def main() -> int:
    args = parse_args()

    if args.list:
        return list_saved_streams(pathlib.Path.cwd())

    output = normalize_output_name(args.filename)
    return record_stream(
        url=args.url,
        out_path=output,
        duration=args.duration,
        blocksize=args.blocksize,
    )


if __name__ == "__main__":
    raise SystemExit(main())
