"""Read and write site files without changing their line endings.

Several pages in this repository are CRLF and several are LF. Python's text mode
silently rewrites CRLF to LF, which turns a four-line fix into a two-thousand-line
diff. Every tool here goes through these two functions instead.

    from _fileio import read_text, write_text
    text, crlf = read_text(path)
    write_text(path, text, crlf)
"""
from __future__ import annotations

import pathlib


def read_text(path: pathlib.Path | str) -> tuple[str, bool]:
    p = pathlib.Path(path)
    text = p.read_bytes().decode("utf-8", "surrogateescape")
    return text, "\r\n" in text


def write_text(path: pathlib.Path | str, text: str, crlf: bool) -> None:
    p = pathlib.Path(path)
    if crlf:
        text = text.replace("\r\n", "\n").replace("\n", "\r\n")
    p.write_bytes(text.encode("utf-8", "surrogateescape"))
