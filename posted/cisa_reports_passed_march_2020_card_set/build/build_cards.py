#!/usr/bin/env python3
"""build_cards.py --out <folder>: draws the four pictures (cards 1 to 4) of this folder and its tables (counts.tsv, elements.tsv, layout.tsv,
cards.tsv) from data/input/ and pages/, with one command.

  python3 -I -B build/build_cards.py --out out
  cd out && sha256sum -c ../build/EXPECTED.sha256
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import card  # noqa: E402


def main(argv):
    if len(argv) != 3 or argv[1] != '--out':
        print(__doc__); return 2
    out = os.path.abspath(argv[2]); os.makedirs(out, exist_ok=True)
    rc = card.draw_all(out)
    print('wrote the cards (cards.tsv) and four tables to', out)
    return rc


if __name__ == '__main__':
    sys.exit(main(sys.argv))
