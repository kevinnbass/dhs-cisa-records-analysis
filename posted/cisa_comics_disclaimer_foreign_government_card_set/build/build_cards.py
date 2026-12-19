#!/usr/bin/env python3
"""build_cards.py --out <folder>: draws card_1_the_count.png and card_2_the_pages.png with counts.tsv, elements.tsv, layout.tsv
and cards.tsv from data/input/ and pages/ (card.py). Byte for byte the same on a second run."""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import card
ap = argparse.ArgumentParser()
ap.add_argument('--out', required=True)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
card.draw_all(a.out)
print('cards drawn in', a.out)
