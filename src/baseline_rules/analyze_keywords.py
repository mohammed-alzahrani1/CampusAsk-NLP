"""Helper for the report: keyword hits per intent + misclassified training questions."""
import re
from collections import Counter

import pandas as pd
from baseline_rules import KEYWORD_RULES, TEXT_COL, LABEL_COL, TRAIN_PATH, keyword_predict

df = pd.read_csv(TRAIN_PATH).dropna(subset=[TEXT_COL, LABEL_COL])
labels = set(df[LABEL_COL])
majority = Counter(df[LABEL_COL]).most_common(1)[0][0]

print("=== Keyword hits per true intent (training set) ===")
for rule_intent, kws in KEYWORD_RULES.items():
    for kw in kws:
        pat = r"\b" + re.escape(kw.lower())
        hits = df[df[TEXT_COL].str.lower().str.contains(pat, regex=True)]
        print(f"{rule_intent:13} {kw:15} -> {dict(Counter(hits[LABEL_COL]))}")

print("\n=== Misclassified training questions ===")
df["pred"] = df[TEXT_COL].apply(lambda t: keyword_predict(t, majority, labels))
for _, r in df[df["pred"] != df[LABEL_COL]].iterrows():
    print(f"[true={r[LABEL_COL]} | pred={r['pred']}] {r[TEXT_COL]}")
