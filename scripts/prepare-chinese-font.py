#!/usr/bin/env python3
"""Subset IBM Plex Sans SC to the characters used in the published site."""

import argparse
from pathlib import Path

from fontTools import subset


ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('font', type=Path, help='Full source font with Chinese glyphs')
    parser.add_argument('output', type=Path, help='Destination WOFF2 file')
    args = parser.parse_args()

    paths = sorted(path for path in (ROOT / 'data').rglob('*') if path.suffix in ('.md', '.json'))
    paths.append(ROOT / 'scripts/assemble.py')
    codepoints = {ord(char) for path in paths for char in path.read_text() if char.isprintable()}
    options = subset.Options()
    options.flavor = 'woff2'
    font = subset.load_font(args.font, options)
    selection = subset.Subsetter(options=options)
    selection.populate(unicodes=sorted(codepoints))
    selection.subset(font)
    subset.save_font(font, args.output, options)


if __name__ == '__main__':
    main()
