#!/usr/bin/env python3
"""Clean AI-generated Chinese text formatting."""

from __future__ import annotations

import argparse
import re
import sys


CODE_FENCE_RE = re.compile(r"(```.*?```)", re.DOTALL)

ABBREVIATIONS = (
    "et al.",
    "e.g.",
    "i.e.",
    "etc.",
    "vs.",
    "Dr.",
    "Prof.",
    "Mr.",
    "Mrs.",
    "Ms.",
    "Fig.",
    "Sec.",
    "No.",
    "Vol.",
)


def _protect(text: str, patterns: list[tuple[str, str]]) -> tuple[str, dict[str, str]]:
    placeholders: dict[str, str] = {}

    for prefix, pattern in patterns:
        def replace(match: re.Match[str]) -> str:
            key = f"__{prefix}_{len(placeholders)}__"
            placeholders[key] = match.group(0)
            return key

        text = re.sub(pattern, replace, text, flags=re.IGNORECASE)

    return text, placeholders


def _restore(text: str, placeholders: dict[str, str]) -> str:
    for key, value in placeholders.items():
        text = text.replace(key, value)
    return text


def fix_line_breaks(text: str) -> str:
    """Merge accidental line breaks inside paragraphs while keeping paragraph breaks."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    blocks = re.split(r"\n\s*\n", text.strip())
    cleaned_blocks: list[str] = []

    for block in blocks:
        lines = [line.strip() for line in block.split("\n")]

        if all(re.match(r"^(\s*[-*+]|\s*\d+[.)])\s+", line) for line in lines if line):
            cleaned_blocks.append("\n".join(lines))
            continue

        cleaned_blocks.append("".join(lines))

    return "\n\n".join(block for block in cleaned_blocks if block)


def fix_spaces(text: str) -> str:
    """Remove unnatural spaces around Chinese characters in mixed text."""
    ascii_unit = r"A-Za-z0-9%‰℃°$¥€£+\-–—×/"
    text = re.sub(rf"([\u4e00-\u9fff])\s+([{ascii_unit}])", r"\1\2", text)
    text = re.sub(rf"([{ascii_unit}])\s+([\u4e00-\u9fff])", r"\1\2", text)
    text = re.sub(r"(?<=[A-Za-z])\s+(?=值|类|型|项|列|组)", "", text)
    text = re.sub(r"(\d+)\s+(%|‰|℃|°|kg|g|mg|m|cm|mm|km|元|美元|分)", r"\1\2", text)
    return text


def fix_punctuation(text: str) -> str:
    """Normalize half-width punctuation only when it touches Chinese context."""
    patterns = [
        ("CODE", r"`[^`]*`"),
        ("URL", r"https?://[^\s]+"),
        ("EMAIL", r"[\w.+-]+@[\w.-]+\.\w+"),
        ("DECIMAL", r"\d+\.\d+"),
        ("ELLIPSIS", r"\.{2,}"),
        ("NUMBERED", r"(?m)^\s*\d+\.\s+"),
    ]

    for abbr in ABBREVIATIONS:
        patterns.append(("ABBR", re.escape(abbr)))

    text, placeholders = _protect(text, patterns)

    chinese = r"\u4e00-\u9fff\u3000-\u303f\uff00-\uffef"
    text = re.sub(rf"\s+([,;:?!])(?=\s*[{chinese}])", r"\1", text)
    text = re.sub(rf"([,;:?!])\s+(?=[{chinese}])", r"\1", text)
    text = re.sub(rf"\s+(\.)(?=\s*[{chinese}])", r"\1", text)
    text = re.sub(rf"(\.)\s+(?=[{chinese}])", r"\1", text)

    replacements = {
        ",": "，",
        ";": "；",
        ":": "：",
        "?": "？",
        "!": "！",
    }

    for half, full in replacements.items():
        text = re.sub(rf"(?<=[{chinese}]){re.escape(half)}", full, text)
        text = re.sub(rf"{re.escape(half)}(?=[{chinese}])", full, text)

    text = re.sub(rf"(?<=[{chinese}])\.", "。", text)
    text = re.sub(rf"\.(?=[{chinese}])", "。", text)
    text = re.sub(rf"(?<=[{chinese}])\(", "（", text)
    text = re.sub(rf"\((?=[{chinese}])", "（", text)
    text = re.sub(rf"(?<=[{chinese}])\)", "）", text)
    text = re.sub(rf"\)(?=[{chinese}])", "）", text)

    return _restore(text, placeholders)


def _process_non_code(text: str) -> str:
    text = fix_line_breaks(text)
    text = fix_spaces(text)
    text = fix_punctuation(text)
    return fix_spaces(text)


def humanize(text: str) -> str:
    """Clean text while preserving fenced code blocks."""
    parts = CODE_FENCE_RE.split(text)
    cleaned: list[str] = []

    for part in parts:
        if part.startswith("```") and part.endswith("```"):
            cleaned.append(part)
        else:
            cleaned.append(_process_non_code(part))

    return "".join(cleaned)


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean AI-generated Chinese text formatting.")
    parser.add_argument("file", nargs="?", help="Input text file")
    parser.add_argument("--text", "-t", help="Input text directly")
    args = parser.parse_args()

    if args.text is not None:
        input_text = args.text
    elif args.file:
        with open(args.file, "r", encoding="utf-8") as f:
            input_text = f.read()
    else:
        input_text = sys.stdin.read()

    print(humanize(input_text), end="")


if __name__ == "__main__":
    main()
