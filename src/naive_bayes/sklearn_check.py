"""
    python src/naive_bayes/sklearn_check.py
"""

from naive_bayes import DATA_DIR, SEED, cross_val_accuracy, load_data, stratified_folds

try:
    from sklearn.feature_extraction.text import CountVectorizer
    from sklearn.naive_bayes import MultinomialNB
except ImportError:
    raise SystemExit("scikit-learn is not installed. Run: python -m pip install scikit-learn")

# Same tokenization as our own tokenize(): letters, digits, apostrophes
TOKEN_PATTERN = r"[A-Za-z0-9']+"


def sklearn_cv_accuracy(train, k, lowercase, ngram_max, alpha=1.0):
    folds = stratified_folds(train, k, SEED)  # same folds as our model
    correct = total = 0
    for i in range(k):
        val = folds[i]
        fit = [r for j, f in enumerate(folds) if j != i for r in f]
        vec = CountVectorizer(lowercase=lowercase, token_pattern=TOKEN_PATTERN,
                              ngram_range=(1, ngram_max))
        X_fit = vec.fit_transform([r["question"] for r in fit])
        clf = MultinomialNB(alpha=alpha).fit(X_fit, [r["intent"] for r in fit])
        preds = clf.predict(vec.transform([r["question"] for r in val]))
        correct += sum(p == r["intent"] for p, r in zip(preds, val))
        total += len(val)
    return correct / total


def main():
    train, _ = load_data(DATA_DIR)
    configs = [
        ("no lowercasing, unigrams", False, 1),
        ("lowercasing,    unigrams", True, 1),
        ("no lowercasing, uni+bi", False, 2),
        ("lowercasing,    uni+bi", True, 2),
    ]
    print("5-fold stratified CV accuracy on training data (alpha=1.0)")
    print(f"  {'setting':28s} {'ours':>6s} {'sklearn':>8s}")
    for name, lower, ngram in configs:
        ours = cross_val_accuracy(train, 5, alpha=1.0, lowercase=lower, ngram_max=ngram)
        theirs = sklearn_cv_accuracy(train, 5, lower, ngram)
        print(f"  {name:28s} {ours:6.3f} {theirs:8.3f}")


if __name__ == "__main__":
    main()