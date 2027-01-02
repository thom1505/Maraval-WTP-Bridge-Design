"""Check tracked project text for invalid UTF-8 and common mojibake."""
import argparse
from pathlib import Path
import re
import sys

EXTENSIONS = {
    ".html", ".htm", ".css", ".js", ".md", ".txt", ".csv", ".json",
    ".py", ".ps1", ".yml", ".yaml", ".svg", ".xml", ".geojson",
    ".toml", ".ini", ".r", ".ipynb", ".sh",
}
# A UTF-8 byte sequence misread as Windows-1252 often starts with
# U+00C3, U+00C2 or U+00E2. Check the following character as well.
continuations = "".join(chr(n) for n in range(0x80, 0xC0))
continuations += "\u0152\u0153\u0160\u0161\u0178\u017d\u017e\u0192\u2020\u2022\u2026\u20ac"
punctuation = "\u20ac\u201a\u201e\u2026\u2020\u2021\u02c6\u2030\u0160\u2039\u0152\u2018\u2019\u201c\u201d\u2022\u2013\u2014\u02dc\u2122\u0161\u203a\u0153\u017e\u0178"
pattern = re.compile(
    "[\u0080-\u009f\ufffd]|\u00c3[" + re.escape(continuations) +
    "]|\u00c2[" + re.escape(continuations) +
    "]|\u00e2[" + re.escape(punctuation) + "]|\u00ef\u00bb\u00bf"
)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", nargs="?", type=Path,
                        default=Path(__file__).resolve().parents[1])
    root = parser.parse_args().root
    errors = []
    count = 0
    for path in sorted(root.rglob("*")):
        if not path.is_file() or ".git" in path.parts or path.suffix.lower() not in EXTENSIONS:
            continue
        count += 1
        try:
            text = path.read_bytes().decode("utf-8-sig")
        except UnicodeDecodeError as error:
            errors.append(f"{path.relative_to(root)}: invalid UTF-8 at byte {error.start}")
            continue
        for match in pattern.finditer(text):
            line = text.count("\n", 0, match.start()) + 1
            errors.append(f"{path.relative_to(root)}:{line}: possible encoding corruption")
    if errors:
        print("\n".join(errors[:100]), file=sys.stderr)
        print(f"{len(errors)} encoding warning(s)", file=sys.stderr)
        return 1
    print(f"UTF-8 check passed for {count} text files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
