#!/usr/bin/env python3
"""Bubble Watcher: swap the listing photos for the Printful mockups (bw-mockups/mb*.json: one mutation + variables per
batch of three listings; built from tools/bw_mockups.py output). Adds the ten new images, unlinks the six flat-lays."""
import os, sys, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aquatic_order as AO
for p in sorted(glob.glob('bw-mockups/mb*.json')):
    b = json.load(open(p))
    try: print(os.path.basename(p), json.dumps(AO.shopify(b['q'], b['v'])), flush=True)
    except BaseException as e: print(os.path.basename(p), 'FAILED', repr(e)[:400], flush=True)
