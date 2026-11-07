#!/usr/bin/env python3
"""Verify Snipe-IT export fixes: per-ID diff between two all-fields CSV exports.

Usage: python3 diff_exports.py OLD.csv NEW.csv

Prints every asset whose Status/Username changed across the exports, plus NEW
rows (IDs present only in the new file). Use after any bulk edit or archive:
each changed row must be explainable by the planned fix. Watch especially for
wrong-direction changes (an asset moving back INTO a bad state) and new IDs
(the export drifted with normal enrollment).
"""
import csv
import sys


def load(fn):
    with open(fn, newline="", encoding="utf-8-sig") as fh:  # BOM on 1st header
        rdr = csv.reader(fh)
        hdr = next(rdr)
        col = {}
        for i, h in enumerate(hdr):
            col.setdefault(h, i)  # all-fields export has duplicate header names
        return {r[col["ID"]]: r for r in rdr}, col


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    old, c0 = load(sys.argv[1])
    new, c1 = load(sys.argv[2])
    changed, new_ids = [], []
    for i, r in new.items():
        if i in old:
            o = old[i]
            os_, ns_ = o[c0["Status"]], r[c1["Status"]]
            ou, nu = o[c0["Username"]].strip(), r[c1["Username"]].strip()
            if os_ != ns_ or ou != nu:
                changed.append((i, os_, ns_, ou or "-", nu or "-"))
        else:
            new_ids.append((i, r[c1["Asset Tag"]], r[c1["Model"]], r[c1["Status"]]))
    print(f"assets whose status/user changed: {len(changed)}")
    for i, o, n, ou, nu in changed:
        print(f"  ID {i}: {o!r} -> {n!r} | user {ou!r} -> {nu!r}")
    print(f"NEW assets (not in old export): {len(new_ids)}")
    for i, tag, model, st in new_ids:
        print(f"  NEW: {i} {tag} {model} {st}")


if __name__ == "__main__":
    main()
