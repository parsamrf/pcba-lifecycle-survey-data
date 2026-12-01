# Data dictionary

All CSV files are UTF-8 (with a byte-order mark so that Excel reads the accents correctly). Multi-label cells hold their codes separated by `; `. The order of codes inside a cell carries no meaning. An empty cell means that no code applies.

## `data/corpus_coding.csv`

One row per corpus work (107 rows). Sorted by `ref`.

| Column | Meaning | Values |
|---|---|---|
| `ref` | Reference number of the work in the article's bibliography | 1-177 |
| `key` | BibTeX citation key used in the article source | text |
| `authors` | Authors as `Family, Given`, separated by `; `. Organizational authors are given as printed in the bibliography | text |
| `title` | Title as printed in the article's bibliography | text |
| `year` | Publication year | integer, 1985-2026 |
| `doi` | Digital object identifier, if the work has one (87 of 107 do) | text, may be empty |
| `contribution_type` | Exactly one value per work | attack, defense, survey, inspection method, security analysis, dataset, benchmark, incident analysis, systematization, evaluation |
| `intro_stages` | Every lifecycle stage at which an exposure studied by the work is introduced. The primary axis of the article's stage counts | S1-S8 |
| `control_stages` | Every stage at which a control proposed, evaluated, or studied by the work is applied. Empty for the 17 works with no control code | S1-S8 |
| `discovery_stages` | Every stage at which an exposure is observed or detected, where the work or incident provides that information | S1-S8, or `not reported` (104 works) |
| `exposure_classes` | Every exposure class the work studies or addresses | X1-X13 |
| `consequence_classes` | Every consequence the work's threat model produces or that its control prevents | K1-K7 |
| `control_categories` | Every control category the work proposes or evaluates. Empty for the 17 works that analyze an attack without a control | C1-C9 |
| `strategic_intent` | Every applicable strategic intent. Empty for 8 works | I1 espionage, I2 IP theft, I3 counterfeiting, I4a disruptive sabotage, I4b degradative sabotage |
| `composes_cross_stage_chain` | `yes` when the work has all three stage fields coded and they do not all name the same single stage | yes, no |

Code meanings are in the `Codebook` sheet of `corpus_coding.xlsx` and in Section III of the article. How the stage fields were derived is described in the README.

## `data/standards_crosswalk.csv`

One row per clause mapping (100 rows: 48 Direct, 24 Partial, 28 Supporting). The same table appears as Table XX of the article.

| Column | Meaning |
|---|---|
| `id` | Row identifier, `CW-001` to `CW-100` |
| `crosswalk_version` | Crosswalk version, `1.0` |
| `pinned_to` | Date to which the clause revisions are pinned, `September 2026` |
| `control_category` | Control category C1-C9 with its name |
| `binds_actor` | Actor groups (R1-R9, Table VII of the article) on which the clauses of this control category place the obligation. Recorded per control category, so it repeats on every row of the category |
| `standards_family` | The column of Table XX: SAE (AS5553E, AS6081A, AS6171A), IPC (1791E, 1782B), NIST SP 800-53 and 800-161, IEC 62443-4-2, or other normative sources |
| `document_revision` | The document the clause belongs to |
| `clause` | Clause identifier and title as printed in Table XX |
| `relationship_strength` | Direct, Partial, or Supporting (Table IX of the article) |
| `rationale` | Reserved for the validation procedure of Section VIII-D. Empty in this release |
| `validation_status` | `not independently validated` on every row |
| `supersession_state` | `current` on every row |

## `data/stated_assessments.csv`

The three components of the exposure-salience index that are stated assessments rather than computed from the coding sheet (Section VII-G, Table XIX).

| Column | Meaning |
|---|---|
| `stage` | S1-S8 |
| `A_accessibility` | Number of access classes that can reach the stage, capped at 3 |
| `C_capability` | Score for the lowest capability tier sufficient for the stage's principal exposure: T1 scores 3, T2 scores 2, T3 scores 1 |
| `I_incident` | Incident evidence: 3 confirmed public incident, 2 reported but contested, 1 laboratory demonstrations only, 0 none |

## `data/corpus_coding.xlsx`

| Sheet | Content |
|---|---|
| `Coding sheet` | The same rows as `corpus_coding.csv` |
| `Codebook` | Meaning of every stage, exposure, consequence, control, and intent code |
| `Indicators` | One 0/1 column per code and per publication period, computed by formula from the coding sheet |
| `Counts` | Every count and cross-tabulation of the article, computed by formula from `Indicators` |
| `Salience` | The exposure-salience index, computed by formula, with both rankings |
| `Standards crosswalk` | The same rows as `standards_crosswalk.csv` |

## `outputs/counts.json`

Written by `scripts/compute_counts.py`. Top-level keys: `works`, `contribution_types`, `works_since_2020`, `works_before_2010`, `works_without_control`, `works_with_discovery_stage`, `cross_stage_chain_works`, `works_per_period`, `per_exposure`, `per_consequence`, `per_control`, `per_intent`, `per_introduction_stage`, `per_control_stage`, the cross-tabulations `intro_stage_x_exposure`, `intro_stage_x_consequence`, `control_stage_x_control`, `intro_stage_x_intent`, `intro_stage_x_period`, `exposure_x_consequence`, the two work counts quoted in Section VII-C, `salience` (the six components, total, works, number of exposure classes, and control-linked works per stage), `rank_by_works`, and `rank_by_salience`. Ties in the rankings are resolved by stage number.
