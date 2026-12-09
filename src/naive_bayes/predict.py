"""
CampusAsk-NLP | Live demo of the selected Naive Bayes model.
Usage (from the repo root):
    python src/naive_bayes/predict.py
    python src/naive_bayes/predict.py "What time does the library open?"

Uses the selected setting: no lowercasing, unigrams, alpha = 1.
Trains on the 80 training rows only.
"""

import math
import sys

from naive_bayes import NaiveBayes, load_data, DATA_DIR


def build_model():
    train, _ = load_data(DATA_DIR)
    return NaiveBayes(alpha=1.0, lowercase=False, ngram_max=1).fit(
        [r["question"] for r in train], [r["intent"] for r in train]
    )


def show_prediction(model, question):
    scores = model.log_scores(question)
    best = max(scores.values())
    exps = {c: math.exp(s - best) for c, s in scores.items()}
    total = sum(exps.values())
    ranked = sorted(exps, key=exps.get, reverse=True)
    print(f"\nPredicted intent: {ranked[0]}")
    for c in ranked:
        print(f"  {c:14s} {exps[c] / total:6.1%}")
    print()


def main():
    model = build_model()
    if len(sys.argv) > 1:
        show_prediction(model, " ".join(sys.argv[1:]))
        return
    print("CampusAsk-NLP demo (Naive Bayes). Type a question, or press Enter to quit.")
    while True:
        question = input("Question: ").strip()
        if not question:
            break
        show_prediction(model, question)


if __name__ == "__main__":
    main()
