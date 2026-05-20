# CLI Audiorecorder

Ein einfacher CLI-Audiorekorder, der einen Internet-Stream fuer eine definierte Dauer als MP3-Datei speichert.

## Aufruf

```bash
python3 cli_audiorecorder.py <url> [--filename=<name>] [--duration=<time>] [--blocksize=<size>]
```

Beispiel:

```bash
python3 cli_audiorecorder.py https://example.com/stream --filename=radio1 --duration=20 --blocksize=1024
```

Help:

```bash
python3 cli_audiorecorder.py -h
```

## Optionen

- `<url>`: URL des Streams (Argument)
- `--filename`: Name der Ausgabedatei (Standard: `myRadio`)
- `--duration`: Aufnahmedauer in Sekunden (Standard: `30`)
- `--blocksize`: Blockgroesse beim Lesen/Schreiben in Bytes (Standard: `64`)
- `--list`: Optional, zeigt alle gespeicherten `*.mp3` Dateien im aktuellen Verzeichnis

## Hinweise

- Wenn bei `--filename` keine Endung angegeben wird, wird automatisch `.mp3` ergaenzt.
- Verwenden Sie eine direkte Stream-URL (z. B. Icecast/Shoutcast). Webseiten-URLs liefern oft HTML statt Audio.
- Nicht-Audio-Antworten (z. B. `text/html`) werden vom Recorder erkannt und mit einer Fehlermeldung abgebrochen.
- Fuer das Tool werden nur Python-Standardbibliotheken verwendet (`argparse`, `urllib`, ...).
