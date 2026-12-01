"""Check that the released data reproduce the numbers printed in the article.

Usage:  python scripts/verify_paper_numbers.py
Exits with status 1 if any check fails.
"""
import csv
import os
import sys
from collections import Counter

from compute_counts import ROOT, compute, load

S = ["S%d" % i for i in range(1, 9)]


def main():
    c = compute(load())
    sal = c["salience"]
    checks = []

    def check(name, got, expected):
        checks.append((name, got == expected, got, expected))

    def values(d):
        return list(d.values())

    check("corpus size", c["works"], 107)
    check("Table II contribution types", c["contribution_types"],
          {"attack": 30, "defense": 20, "survey": 16, "inspection method": 15, "security analysis": 9,
           "dataset": 5, "benchmark": 4, "incident analysis": 4, "systematization": 3, "evaluation": 1})
    check("works since 2020 / before 2010", (c["works_since_2020"], c["works_before_2010"]), (47, 11))
    check("works without a control code", c["works_without_control"], 17)
    check("works with a discovery stage", c["works_with_discovery_stage"], 3)
    check("Section VII-H cross-stage chain works", c["cross_stage_chain_works"], 2)
    check("works per period", values(c["works_per_period"]), [5, 6, 18, 31, 47])
    check("exposure classes X1-X13", values(c["per_exposure"]),
          [19, 6, 12, 0, 22, 6, 6, 36, 7, 14, 21, 9, 8])
    check("Table VI consequence classes", values(c["per_consequence"]), [46, 20, 39, 17, 24, 8, 24])
    check("Table VIII control categories", values(c["per_control"]), [11, 5, 8, 8, 7, 19, 43, 4, 3])
    check("Fig. 9(a) introduction stage", values(c["per_introduction_stage"]),
          [32, 0, 24, 8, 42, 22, 37, 12])
    check("control-application stage", values(c["per_control_stage"]), [16, 0, 19, 5, 36, 19, 38, 12])

    matrices = {
        "Fig. 9(b)": ("intro_stage_x_exposure", [
            [16, 6, 12, 0, 1, 2, 0, 12, 1, 6, 2, 1, 0], [0] * 13,
            [10, 0, 0, 0, 13, 0, 0, 6, 4, 0, 1, 6, 3], [0, 1, 2, 0, 0, 6, 0, 0, 0, 3, 0, 2, 0],
            [5, 0, 1, 0, 13, 0, 6, 28, 3, 1, 10, 3, 1], [1, 0, 1, 0, 15, 0, 1, 12, 7, 1, 1, 5, 2],
            [1, 0, 7, 0, 3, 3, 0, 3, 1, 14, 20, 3, 1], [0, 0, 0, 0, 6, 0, 0, 0, 2, 0, 0, 5, 8]]),
        "Fig. 9(c)": ("intro_stage_x_consequence", [
            [20, 1, 17, 15, 8, 5, 1], [0] * 7, [8, 2, 2, 7, 14, 3, 13], [5, 4, 4, 2, 0, 0, 0],
            [11, 8, 21, 4, 9, 2, 12], [5, 0, 9, 1, 8, 1, 16], [22, 16, 8, 2, 1, 4, 2],
            [3, 1, 0, 0, 6, 1, 9]]),
        "Fig. 10(a)": ("control_stage_x_control", [
            [11, 2, 3, 0, 2, 0, 3, 2, 0], [0] * 9, [1, 0, 0, 0, 1, 12, 11, 0, 0],
            [1, 3, 1, 0, 0, 2, 0, 0, 0], [1, 1, 1, 1, 4, 9, 26, 0, 0], [0, 0, 0, 2, 0, 12, 10, 0, 0],
            [4, 5, 8, 8, 5, 4, 14, 4, 0], [0, 0, 0, 0, 0, 7, 6, 0, 3]]),
        "Fig. 10(b)": ("intro_stage_x_intent", [
            [21, 4, 1, 14, 10], [0] * 5, [8, 2, 14, 8, 9], [8, 5, 0, 0, 0], [18, 14, 15, 4, 3],
            [6, 6, 16, 0, 4], [24, 17, 3, 2, 2], [3, 1, 7, 0, 3]]),
        "Fig. 10(c)": ("intro_stage_x_period", [
            [1, 2, 7, 6, 16], [0] * 5, [0, 2, 11, 9, 2], [0, 0, 0, 5, 3], [1, 0, 3, 9, 29],
            [1, 1, 4, 8, 8], [4, 1, 5, 14, 13], [0, 3, 5, 3, 1]]),
    }
    for name, (key, expected) in matrices.items():
        for stage, row in zip(S, expected):
            check("%s row %s" % (name, stage), values(c[key][stage]), row)

    table_xix = [[3, 2, 2, 3, 1, 3, 14, 32], [0, 2, 2, 0, 3, 0, 7, 0], [2, 3, 3, 3, 1, 3, 15, 24],
                 [2, 2, 3, 2, 2, 1, 12, 8], [3, 2, 2, 3, 0, 3, 13, 42], [3, 2, 3, 3, 1, 3, 15, 22],
                 [3, 3, 3, 3, 0, 3, 15, 37], [2, 2, 3, 3, 1, 3, 14, 12]]
    for stage, row in zip(S, table_xix):
        check("Table XIX %s" % stage,
              [sal[stage][k] for k in ("D", "A", "C", "K", "E", "I", "total", "works")], row)
    check("rank by works", c["rank_by_works"], ["S5", "S7", "S1", "S3", "S6", "S8", "S4", "S2"])
    check("rank by salience", c["rank_by_salience"], ["S3", "S6", "S7", "S1", "S8", "S5", "S4", "S2"])
    check("works in X8, X5, X11, or X1", c["works_in_X8_X5_X11_X1"], 73)
    check("works in X2, X9, X12, or X6", c["works_in_X2_X9_X12_X6"], 25)
    x = c["exposure_x_consequence"]
    check("X5 with K7", x["X5"]["K7"], 21)
    check("X11 with K1, K2", (x["X11"]["K1"], x["X11"]["K2"]), (10, 12))
    check("X8 with K3, K1, K4, K7, K5", [x["X8"][k] for k in ("K3", "K1", "K4", "K7", "K5")],
          [22, 17, 10, 9, 8])

    with open(os.path.join(ROOT, "data", "standards_crosswalk.csv"), encoding="utf-8-sig") as fh:
        cw = list(csv.DictReader(fh))
    check("crosswalk mappings", len(cw), 100)
    check("crosswalk strengths", dict(Counter(r["relationship_strength"] for r in cw)),
          {"Direct": 48, "Partial": 24, "Supporting": 28})

    failed = [x for x in checks if not x[1]]
    for name, _, got, expected in failed:
        print("FAIL", name, "| got", got, "| expected", expected)
    print("%d checks, %d passed, %d failed" % (len(checks), len(checks) - len(failed), len(failed)))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
