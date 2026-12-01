"""Compute every corpus count and the exposure-salience index from the coding sheet.

Input : data/corpus_coding.csv, data/stated_assessments.csv
Output: outputs/counts.json
Needs only the Python standard library.

Usage:  python scripts/compute_counts.py
"""
import csv
import json
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

STAGES = ["S%d" % i for i in range(1, 9)]
EXPOSURES = ["X%d" % i for i in range(1, 14)]
CONSEQUENCES = ["K%d" % i for i in range(1, 8)]
CONTROLS = ["C%d" % i for i in range(1, 10)]
INTENTS = ["I1", "I2", "I3", "I4a", "I4b"]
PERIODS = [("1985-1999", 1985, 1999), ("2000-2009", 2000, 2009), ("2010-2014", 2010, 2014),
           ("2015-2019", 2015, 2019), ("2020-2026", 2020, 2026)]


def labels(value):
    """Split a '; '-separated multi-label cell. 'not reported' carries no label."""
    if value == "not reported":
        return []
    return [x.strip() for x in value.split(";") if x.strip()]


def load():
    with open(os.path.join(ROOT, "data", "corpus_coding.csv"), encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def band(value, upper_bounds):
    for score, bound in enumerate(upper_bounds):
        if value <= bound:
            return score
    return len(upper_bounds)


def compute(rows):
    def has(row, field, label):
        return label in labels(row[field])

    def per(field, names):
        return {n: sum(has(r, field, n) for r in rows) for n in names}

    def cross(f1, n1, f2, n2):
        """Number of works carrying both codes (co-occurrence across multi-label fields)."""
        return {a: {b: sum(has(r, f1, a) and has(r, f2, b) for r in rows) for b in n2} for a in n1}

    types = {}
    for r in rows:
        types[r["contribution_type"]] = types.get(r["contribution_type"], 0) + 1

    out = {
        "works": len(rows),
        "contribution_types": types,
        "works_since_2020": sum(int(r["year"]) >= 2020 for r in rows),
        "works_before_2010": sum(int(r["year"]) < 2010 for r in rows),
        "works_without_control": sum(not labels(r["control_categories"]) for r in rows),
        "works_with_discovery_stage": sum(bool(labels(r["discovery_stages"])) for r in rows),
        "cross_stage_chain_works": sum(r["composes_cross_stage_chain"] == "yes" for r in rows),
        "works_per_period": {p: sum(lo <= int(r["year"]) <= hi for r in rows) for p, lo, hi in PERIODS},
        "per_exposure": per("exposure_classes", EXPOSURES),
        "per_consequence": per("consequence_classes", CONSEQUENCES),
        "per_control": per("control_categories", CONTROLS),
        "per_intent": per("strategic_intent", INTENTS),
        "per_introduction_stage": per("intro_stages", STAGES),
        "per_control_stage": per("control_stages", STAGES),
        "intro_stage_x_exposure": cross("intro_stages", STAGES, "exposure_classes", EXPOSURES),
        "intro_stage_x_consequence": cross("intro_stages", STAGES, "consequence_classes", CONSEQUENCES),
        "control_stage_x_control": cross("control_stages", STAGES, "control_categories", CONTROLS),
        "intro_stage_x_intent": cross("intro_stages", STAGES, "strategic_intent", INTENTS),
        "intro_stage_x_period": {
            s: {p: sum(has(r, "intro_stages", s) and lo <= int(r["year"]) <= hi for r in rows)
                for p, lo, hi in PERIODS} for s in STAGES},
        "exposure_x_consequence": cross("exposure_classes", EXPOSURES, "consequence_classes",
                                        CONSEQUENCES),
        "works_in_X8_X5_X11_X1": sum(bool({"X8", "X5", "X11", "X1"} & set(labels(r["exposure_classes"])))
                                     for r in rows),
        "works_in_X2_X9_X12_X6": sum(bool({"X2", "X9", "X12", "X6"} & set(labels(r["exposure_classes"])))
                                     for r in rows),
    }

    with open(os.path.join(ROOT, "data", "stated_assessments.csv"), encoding="utf-8") as fh:
        stated = {r["stage"]: r for r in csv.DictReader(fh)}

    salience = {}
    for s in STAGES:
        n_classes = sum(v > 0 for v in out["intro_stage_x_exposure"][s].values())
        k = out["intro_stage_x_consequence"][s]
        if k["K6"]:
            k_score = 3
        elif k["K4"] or k["K5"]:
            k_score = 2
        elif any(k.values()):
            k_score = 1
        else:
            k_score = 0
        linked = sum(has(r, "intro_stages", s) and bool(labels(r["control_categories"])) for r in rows)
        row = {"D": band(n_classes, [0, 3, 7]),
               "A": int(stated[s]["A_accessibility"]),
               "C": int(stated[s]["C_capability"]),
               "K": k_score,
               "E": 3 - band(linked, [0, 9, 29]),
               "I": int(stated[s]["I_incident"])}
        row["total"] = sum(row.values())
        row["works"] = out["per_introduction_stage"][s]
        row["exposure_classes"] = n_classes
        row["control_linked_works"] = linked
        salience[s] = row
    out["salience"] = salience
    # ties are resolved by stage number
    out["rank_by_works"] = sorted(STAGES, key=lambda s: (-salience[s]["works"], s))
    out["rank_by_salience"] = sorted(STAGES, key=lambda s: (-salience[s]["total"], s))
    return out


def main():
    out = compute(load())
    os.makedirs(os.path.join(ROOT, "outputs"), exist_ok=True)
    with open(os.path.join(ROOT, "outputs", "counts.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2)
    print("works:", out["works"])
    print("introduction stage:", out["per_introduction_stage"])
    print("salience totals:", {s: v["total"] for s, v in out["salience"].items()})
    print("rank by salience:", out["rank_by_salience"])
    print("wrote outputs/counts.json")


if __name__ == "__main__":
    main()
