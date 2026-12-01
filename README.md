# Data and code for "Beyond the Attack Surface: A Lifecycle Survey of PCBA Security, Accountability, and Assurance"

Xavier Ramus, Parsa Mirfasihi, Sadman Shahil, Josh Dean, Muhtasim Alam Chowdhury, Pratik Satam, and Soheil Salehi

## Contents

Release 1.0.0. Column-by-column documentation is in [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

| Path | Description |
|---|---|
| `data/corpus_coding.csv` | Coding sheet, one row per corpus work (107 works). `ref` is the reference number in the article |
| `data/corpus_coding.xlsx` | The same sheet as a workbook, with the codebook, live-formula counts, the salience index, and the crosswalk |
| `data/stated_assessments.csv` | The three stated (not computed) salience components: A, C, and I |
| `data/standards_crosswalk.csv` | The 100 clause mappings of the standards crosswalk (48 Direct, 24 Partial, 28 Supporting) |
| `scripts/compute_counts.py` | Computes every corpus count and the exposure-salience index |
| `scripts/verify_paper_numbers.py` | Checks that the data reproduce the numbers printed in the article |
| `scripts/generate_figures.py` | Regenerates the data shown in Figs. 9-11 (the published figures use a different visual design) |
| `outputs/` | Output of the two generating scripts |
| `DATA_DICTIONARY.md` | Every column and value of every data file |
| `CITATION.cff` | Citation metadata for this release |

## Reproducing the results

Python 3.8 or later. Only the figure script needs a third-party package (`matplotlib`).

```
python scripts/compute_counts.py
python scripts/verify_paper_numbers.py
pip install -r requirements.txt
python scripts/generate_figures.py
```

The CSV files are the source of truth for the scripts. The workbook is a static copy: edits to a CSV do not propagate to it, and edits to its coding sheet change its own formula results only.

## Coding scheme

Each work has one contribution type. All other fields can hold several codes, separated by `; `. The codebook (stages S1-S8, exposure classes X1-X13, consequence classes K1-K7, control categories C1-C9, strategic intents I1-I4b) is on the `Codebook` sheet of the workbook and follows Section III of the article.

### Stage fields

The article separates three stage variables: introduction, control application, and discovery. The introduction and control-application fields were derived, with AI assistance, from a single set of lifecycle stages originally coded for each work, using the rule below.

**Introduction stage.** For each exposure class of a work, take the stages that Table IV lists for that class and that were also originally coded for the work. If there are none, take the default stage of the class. The result is the union over the work's classes.

| Class | Table IV stages | Default |
|---|---|---|
| X1 | S1, S3 | S1 |
| X2 | S1 | S1 |
| X3 | S1 | S1 |
| X4 | S2 | S2 |
| X5 | S3, S5, S6, S8 | S3 |
| X6 | S4 | S4 |
| X7 | S5, S6 | S5 |
| X8 | S5, S6 | S5 |
| X9 | S3, S6, S8 | S6 |
| X10 | S7 | S7 |
| X11 | S5, S7, S8 | S7 |
| X12 | S2-S8 | S5 |
| X13 | S8 | S8 |

**Control-application stage.** The same rule, applied to each control category using the stages of Table VIII. Works with no control code have no control-application stage.

| Category | Table VIII stages | Default |
|---|---|---|
| C1 | S1 | S1 |
| C2 | S1, S4, S7 | S4 |
| C3 | S1, S4, S5, S7 | S4 |
| C4 | S5, S6, S7 | S7 |
| C5 | S1, S5, S7 | S1 |
| C6 | S2-S6, S8 | S5 |
| C7 | S3, S5, S6, S7 | S5 |
| C8 | S7 | S7 |
| C9 | S8 | S8 |

**Manual overrides (12).**

| Work (citation key) | Field | Value used |
|---|---|---|
| Adee2008KillSwitch, Bhunia2014Trojan, He2017EMTrojan, Karri2010Trustworthy, Tehranipoor2010Survey, Xiao2016Trojans | Introduction | S1; S3 |
| Junior2022WPCB, Pramerdorfer2015DSLR | Control application | S8 |
| Zhao2025PCBFen, Salmani2013TrustHub | Control application | S1 |
| Janushkevich2020FakeCisco, Skorobogatov2012Backdoor | Control application | S7 |

**Discovery stage.** Recorded for three works only (the incident analyses behind the three cases of Section IX). All others read `not reported`, and no corpus-wide discovery distribution is claimed.

**Cross-stage chain (`composes_cross_stage_chain`).** `yes` when a work has all three stage fields coded and they do not all name the same single stage. This gives the count of 2 in Section VII-H. Lee2016Ukraine has all three fields but every one is S7, so it is `no`.

## Reading the counts

Stage, exposure, consequence, control, and intent codes are assigned **per work**. A cell in a cross-tabulation counts the works that carry both codes. It does not by itself assert that the exposure class originates at that stage, or that the consequence follows from that stage-class pair. This is why a few cells pair a stage with a class that Table IV does not list for it. The salience components D and K are computed from these co-occurrences.

## Limitations

* The corpus was coded once, without an independent second coder, so there is no inter-rater agreement statistic.
* The stage fields depend on the rule and overrides above. A different rule gives different stage counts.

## Known differences between the coding sheet and the article

The article's tables and case studies sometimes group a work by how it is discussed, while the sheet records one set of codes per work. `ref` numbers are given in brackets.

| Where in the article | Work | Article | Coding sheet |
|---|---|---|---|
| Table X and Section IV-G | Kune2013GhostTalk [100], Mohammed2024IEMI [102] | Listed under S7, where the exposure is exercised | Introduced at S1 |
| Section IV-G | Giechaskiel2020Taxonomy [16] | Discussed under S7 | Introduced at S1 |
| Section IX, Case 3 | Lee2016Ukraine | Enabling exposure introduced at S1, discovered at S7 | Introduced and discovered at S7 (class X10) |
| Section IX, Case 1 | Janushkevich2020FakeCisco | Introduced at S1, S5, S3, and S6 | Introduced at S1, S5, S6 |
| Section IX, Case 2 | SASC2012Counterfeit | Introduced and installed at S8, S3, S6, S5 | Also includes S7 |
| Table X | Boneh1997Faults [29], Chen2021VoltPillager [73] | Listed under X11 | X3, X10 |
| Table X | Skorobogatov2012Backdoor [89] | Listed under X1 | X3, X10 |
| Table X | Guin2014JETTA [91], Tehranipoor2015Book [92] | Listed under X1 | X5, X12 |

## Standards crosswalk

Version 1.0, pinned to the clause revisions cited in the article as of September 2026. The mappings are one team's interpretation and have **not** been independently validated; every row says so. The `rationale` column is empty and is reserved for the validation procedure of Section VIII-D. `binds_actor` is recorded per control category, as in Table XX.

## Verification

Before release the data were checked against the final article:

* `scripts/verify_paper_numbers.py` runs 69 checks and all pass. They cover the corpus size, Tables II, VI, VIII, and XIX, every stage-by-class matrix of Figs. 9 and 10, both rankings, the counts quoted in Sections VII-A to VII-H, and the 100 crosswalk mappings (48 Direct, 24 Partial, 28 Supporting).
* The `ref` number, title, and year of all 107 works match the bibliography of the article. The 87 works that carry a DOI were checked against the Crossref registry.
* The 100 crosswalk rows match Table XX of the article clause by clause.
* The workbook reproduces every count of `outputs/counts.json` through its own formulas.

What has **not** been done: no second coder has reviewed the stage fields, and the crosswalk has not been independently validated (see the limitations below and Section VIII-D of the article).

## Corrections

Please open an issue to report a coding error or propose a different code, and cite the `ref` number and the field concerned.
