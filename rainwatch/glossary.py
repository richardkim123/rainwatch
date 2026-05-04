"""Short plain-language strings for the Streamlit UI."""

GLOSSARY_MD = """
**Holdout / test period** — The most recent chunk of calendar days that the model never saw during training.
We use it like a final exam: it answers “how would this have done on fresh dates?”

**ROC-AUC** — How well the model ranks rainy vs dry days using predicted probability (1 = perfect ranking).
It does not tell you if probabilities are “well calibrated,” only ordering strength.

**Average precision (PR-style summary)** — Summary of precision vs recall across thresholds; useful when
rainy days are rare.

**Brier score** — A number that penalizes wrong *confidence* (lower is better). If the model says 90% often
and is wrong, the score gets worse.

**Log loss** — Another probability penalty (lower is better), sensitive to overconfident mistakes.

**Reliability / calibration** — If the model says “about 30% chance” for many days, roughly 30% of those
days should actually be rainy. The diagonal line is “perfect honesty.”

**Sanity check table** — A small recent slice of real rows so you can eyeball predictions against outcomes.

**Decision threshold** — The cutoff used to turn probabilities into a yes/no label (here, “predict rain”
if probability ≥ threshold). You can move it to prefer fewer false alarms or fewer misses.
"""

OVERVIEW_LEAD = """
RainWatch estimates **tomorrow’s chance of measurable rain** (at least **0.1 mm** in a day) from past daily
weather. Numbers below were scored on **held-out recent dates** — days the model did not train on — so they
are a fair read on generalization.
"""

CAL_MAP_INTRO = """
**Rain calendar** shows the model’s **chance of rain for each calendar day** in the history you downloaded
(issued from the **previous evening**’s weather). The **map** shows **where** that single-point forecast applies
— a fixed grid near town — not a street-by-street rain pattern.
"""
