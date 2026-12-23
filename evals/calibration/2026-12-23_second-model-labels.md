# The kit, filled by two more models: 2026-12-23

**Not a human calibration.** No person labelled anything here. The owner decided not to
([decision 31](../../DECISIONS.md#31-no-person-will-label-and-the-reports-keep-saying-so)).

## What was done

Two models filled the kit of [LABELLING.md](LABELLING.md) (seed 20261027), each in a session of
its own, with section 3 of that guide and the judge's rubric. They were told to read nothing
else and to decide each row by reading it.

What was not blind: the guide says that about half of the judge rows were altered, and some of
the documentation sections in the retrieval rows describe this sheet. They say that the earlier
model called rows 3, 7 and 16 unfaithful, that the judge calls them faithful and that the judge
is right. Those are the rows where both new models differ from the earlier labels, so their
agreement with the judge there is not independent evidence. One of the two said it had seen
this. The instructions were followed on trust; nothing prevented reading other files.

## What it shows

- **The judge's rows.** The two agree with each other on 29 of 30 and with the judge on 29 and
  30. The row they differ on is 13, which was not altered: the explanation says that no day
  lacks a row, and an earlier query had returned 45 rows for 46 days. The stricter model also
  noted a pool address misquoted in it.
- **Against the earlier labels of the sheet**, 26 of 30 (rows 3, 7, 13 and 16 differ) and 27 of
  30 (3, 7 and 16).
- **The retrieval rows.** Both gave the same 68 answers. They confirm the 25 sections already
  labelled and say that 11 more also answer. If they are right, the recall in `docs/EVALS.md`
  counts some right answers as misses. The other 24 cases were not checked. The cases were not changed:
  adding the sections now would raise a figure already published on `test`.

The two models, the earlier one and the judge are all of one family. Agreeing with each other
is weaker evidence than it looks.

## Between the two

Two models, no person: `2026-12-23_model-labels_opus-5-6.csv` against
`2026-12-23_model-labels_sonnet-5-6.csv`.

| Rows | Compared | Same label | Cohen's kappa | Different |
|---|---|---|---|---|
| judge | 30 | 29 | 0.933 | j13 |
| retrieval | 68 | 68 | 1.000 | none |

## `claude-opus-5-6`

Labels: 2026-12-23_model-labels_opus-5-6.csv, 98 rows.

### The judge

**NOT A HUMAN CALIBRATION.** The labels of this sheet were written by a model, not by a person. Every figure below is agreement between two models. It does not say how well the judge agrees with a person, and must not be reported as a calibration of the judge.

Labels written by: claude-opus-5-6, on 2026-12-23

| Agreement between the labelling model and the judge | |
|---|---|
| Rows of the sheet | 30 |
| Rows with a label and a verdict | 30 |
| Rows the judge gave no verdict on | 0 |
| Percent agreement, between two models | 0.967 |
| Cohen's kappa, between two models | 0.933 |

| Labelling model, down; judge, across | faithful | unfaithful |
|---|---|---|
| faithful | 14 | 0 |
| unfaithful | 1 | 15 |

Altered rows caught: not computed here, because it needs the sheet's key; see evals/calibration/LABELLING.md.

### Retrieval

| The second model's answers against the model's labels | |
|---|---|
| Cases | 20 |
| Sections judged | 68 |
| Percent agreement, by section | 0.838 |
| Cohen's kappa, by section | 0.681 |
| Cases where a section the model labelled answers, for the second model | 20 |
| Cases where no section shown answers, for the second model | 0 |
| Cases where the two chose the same sections | 11 |

| Second model, down; model's labels, across | yes | no |
|---|---|---|
| yes | 25 | 11 |
| no | 0 | 32 |

## `claude-sonnet-5-6`

Labels: 2026-12-23_model-labels_sonnet-5-6.csv, 98 rows.

### The judge

**NOT A HUMAN CALIBRATION.** The labels of this sheet were written by a model, not by a person. Every figure below is agreement between two models. It does not say how well the judge agrees with a person, and must not be reported as a calibration of the judge.

Labels written by: claude-sonnet-5-6, on 2026-12-23

| Agreement between the labelling model and the judge | |
|---|---|
| Rows of the sheet | 30 |
| Rows with a label and a verdict | 30 |
| Rows the judge gave no verdict on | 0 |
| Percent agreement, between two models | 1.000 |
| Cohen's kappa, between two models | 1.000 |

| Labelling model, down; judge, across | faithful | unfaithful |
|---|---|---|
| faithful | 15 | 0 |
| unfaithful | 0 | 15 |

Altered rows caught: not computed here, because it needs the sheet's key; see evals/calibration/LABELLING.md.

### Retrieval

| The second model's answers against the model's labels | |
|---|---|
| Cases | 20 |
| Sections judged | 68 |
| Percent agreement, by section | 0.838 |
| Cohen's kappa, by section | 0.681 |
| Cases where a section the model labelled answers, for the second model | 20 |
| Cases where no section shown answers, for the second model | 0 |
| Cases where the two chose the same sections | 11 |

| Second model, down; model's labels, across | yes | no |
|---|---|---|
| yes | 25 | 11 |
| no | 0 | 32 |
