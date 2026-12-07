"""CampusAsk-NLP: reproduce the evaluation and check the manual error study.

Run from the repository root:
    python evaluation/evaluate.py --check  # verify existing results without writing
    python evaluation/evaluate.py          # regenerate the 11 computed CSV files

Dependencies: pandas, scikit-learn. The existing team models must be present.
The two manually written error-analysis files are not overwritten.
"""

import argparse
import csv
import io
import sys
from collections import Counter
from pathlib import Path

import pandas as pd
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "evaluation"
LABELS = ["Hours", "Fees", "Location", "Registration", "Contact"]
MODELS = ["majority_baseline", "keyword_rules", "nb_lowercase_on", "nb_lowercase_off"]
ERROR_FIELDS = ["model", "question_id", "style", "question", "true_intent", "pred_intent"]

# Import the team's implementations rather than maintaining duplicate models.
sys.path.insert(0, str(ROOT))
from src.baseline_rules.baseline_rules import keyword_predict
from src.naive_bayes.naive_bayes import NaiveBayes, cross_val_accuracy, load_data


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_split(filename, size, split):
    df = pd.read_csv(DATA / filename, encoding="utf-8-sig", keep_default_na=False)
    fields = ["question_id", "question", "intent", "style", "split"]
    require(set(fields).issubset(df.columns), f"Missing columns in {filename}")
    require(len(df) == size, f"Expected {size} rows in {filename}")
    require(df[fields].astype(str).apply(lambda c: c.str.strip().ne("")).all().all(),
            f"Blank values in {filename}")
    require(df["question_id"].is_unique, f"Duplicate question IDs in {filename}")
    require(df["split"].str.strip().str.lower().eq(split).all(), f"Invalid split in {filename}")
    require(Counter(df["intent"]) == Counter({label: size // len(LABELS) for label in LABELS}),
            f"Unexpected class distribution in {filename}")
    return df


def select_nb(train):
    # Choose the final NB setting using training cross-validation only.
    configs = [(False, 1), (True, 1), (False, 2), (True, 2)]
    scores = []
    print("5-fold stratified training CV (alpha=1.0):")
    for lowercase, ngram_max in configs:
        score = cross_val_accuracy(train, 5, alpha=1.0,
                                   lowercase=lowercase, ngram_max=ngram_max)
        scores.append((score, lowercase, ngram_max))
        print(f"  lowercase={lowercase}, ngram_max={ngram_max}: {score:.3f}")
    best = max(scores, key=lambda item: (item[0], item[1], -item[2]))
    print(f"Selected NB: lowercase={best[1]}, ngram_max={best[2]}, CV={best[0]:.3f}")
    return best[1], best[2]


def get_predictions(train, test):
    train_labels = train["intent"].tolist()
    questions = test["question"].tolist()
    # In the balanced training split, the team's tie-break selects Hours.
    majority = Counter(train_labels).most_common(1)[0][0]
    valid_labels = set(train_labels)
    predictions = {
        "majority_baseline": [majority] * len(test),
        "keyword_rules": [keyword_predict(q, majority, valid_labels) for q in questions],
    }

    nb_train, nb_test = load_data(DATA)
    # Confirm the team's loader uses the same fixed rows, not a different split.
    for actual, loaded in [(train, nb_train), (test, nb_test)]:
        fields = ["question_id", "question", "intent", "style", "split"]
        expected = actual[fields].set_index("question_id").to_dict("index")
        observed = {r["question_id"]: {f: r[f] for f in fields[1:]} for r in loaded}
        require(len(loaded) == len(actual) and observed == expected,
                "Naive Bayes data loader does not match the fixed split")

    final_cfg = select_nb(nb_train)
    nb_questions = [r["question"] for r in nb_train]
    nb_labels = [r["intent"] for r in nb_train]

    def predict_nb(lowercase, ngram_max):
        model = NaiveBayes(alpha=1.0, lowercase=lowercase, ngram_max=ngram_max)
        return model.fit(nb_questions, nb_labels).predict(questions)

    # Both unigram settings are retained for the already reported comparison.
    predictions["nb_lowercase_on"] = predict_nb(True, 1)
    predictions["nb_lowercase_off"] = predict_nb(False, 1)

    final_file = ROOT / "src/naive_bayes/predictions_naive_bayes.csv"
    saved = pd.read_csv(final_file, encoding="utf-8-sig", keep_default_na=False)
    require({"question_id", "predicted_intent"}.issubset(saved.columns),
            "Missing columns in the team's final predictions")
    require(saved["question_id"].is_unique and set(saved["question_id"]) == set(test["question_id"]),
            "Final NB predictions must contain every test ID exactly once")
    saved_by_id = saved.set_index("question_id")["predicted_intent"]
    final_saved = saved_by_id.loc[test["question_id"]].tolist()
    if final_cfg == (True, 1):
        final_reproduced = predictions["nb_lowercase_on"]
    elif final_cfg == (False, 1):
        final_reproduced = predictions["nb_lowercase_off"]
    else:
        final_reproduced = predict_nb(*final_cfg)
    require(final_saved == final_reproduced,
            "The team's saved final NB predictions differ from the CV-selected model")
    print(f"Final NB predictions match: {len(test)}/{len(test)}; "
          f"test accuracy={accuracy_score(test['intent'], final_saved):.2%}")
    for name, values in predictions.items():
        require(len(values) == len(test) and set(values).issubset(LABELS),
                f"Invalid predictions for {name}")
    return predictions


def evaluate(test, predictions):
    outputs = {}
    summary = []
    errors = []
    truth = test["intent"].tolist()
    comparison = test[["question_id", "question", "intent"]].rename(columns={"intent": "true_intent"})

    for name in MODELS:
        pred = predictions[name]
        comparison[name] = pred
        acc = accuracy_score(truth, pred)
        precision, recall, f1, support = precision_recall_fscore_support(
            truth, pred, labels=LABELS, zero_division=0)
        outputs[f"{name}_metrics.csv"] = pd.DataFrame({
            "intent": LABELS, "precision": precision.round(4), "recall": recall.round(4),
            "f1": f1.round(4), "support": support,
        })
        matrix = pd.DataFrame(confusion_matrix(truth, pred, labels=LABELS),
                              columns=[f"pred_{label}" for label in LABELS])
        matrix.insert(0, "", [f"true_{label}" for label in LABELS])
        outputs[f"{name}_confusion_matrix.csv"] = matrix

        error_count = 0
        for row, guess in zip(test.to_dict("records"), pred):
            if row["intent"] != guess:
                error_count += 1
                errors.append({"model": name, "question_id": row["question_id"],
                               "style": row["style"], "question": row["question"],
                               "true_intent": row["intent"], "pred_intent": guess})
        summary.append({"model": name, "accuracy": acc, "errors": error_count})
        print(f"{name:22s} accuracy={acc:.2%}  macro-F1={f1.mean():.4f}  errors={error_count}")

    outputs["summary.csv"] = pd.DataFrame(summary)
    outputs["test_predictions_comparison.csv"] = comparison
    outputs["all_model_errors_pooled.csv"] = pd.DataFrame(errors, columns=ERROR_FIELDS)
    return outputs


def check_error_analysis(errors, required):
    path = OUT / "error_analysis_20_cases.csv"
    if not path.exists():
        require(not required, f"Missing manual error-analysis file: {path.name}")
        print("Manual error-analysis CSV not found; no qualitative explanations generated.")
        return
    reviewed = pd.read_csv(path, encoding="utf-8-sig", keep_default_na=False)
    require(set(ERROR_FIELDS + ["error_category", "analysis"]).issubset(reviewed.columns),
            "Missing fields in the manual error analysis")
    require(len(reviewed) == 20, "Expected 20 reviewed error instances")
    require(not reviewed.duplicated(["model", "question_id"]).any(),
            "Duplicate model/question pairs in the manual error analysis")
    require(reviewed[["error_category", "analysis"]].apply(lambda c: c.str.strip().ne("")).all().all(),
            "Missing qualitative error categories or explanations")
    actual = {tuple(row) for row in errors[ERROR_FIELDS].itertuples(index=False, name=None)}
    selected = {tuple(row) for row in reviewed[ERROR_FIELDS].itertuples(index=False, name=None)}
    require(selected.issubset(actual), "Manual error analysis includes a row not in the computed errors")
    require((OUT / "error_analysis_20_cases.md").is_file(), "Missing manual error-analysis Markdown")
    print(f"Manual error analysis: {len(reviewed)}/{len(reviewed)} instances match; "
          f"{reviewed['question_id'].nunique()} distinct questions; {len(errors)} pooled errors.")
    print("Qualitative explanations remain manual interpretations, not proven causes.")


def save_or_check(outputs, check_only):
    if not check_only:
        OUT.mkdir(parents=True, exist_ok=True)
    for name, df in outputs.items():
        path = OUT / name
        if check_only:
            require(path.is_file(), f"Missing output: {name}")
            with path.open(encoding="utf-8-sig", newline="") as file:
                existing = list(csv.reader(file))
            generated = list(csv.reader(io.StringIO(df.to_csv(index=False))))
            require(existing == generated, f"Output mismatch: {name}")
        else:
            df.to_csv(path, index=False, encoding="utf-8")
    action = "verified" if check_only else "written"
    print(f"PASS: {len(outputs)} computed CSV files {action}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify existing CSVs without changing them")
    args = parser.parse_args()
    train = read_split("CampusAsk_Train_80.csv", 80, "train")
    test = read_split("CampusAsk_Test_20.csv", 20, "test")
    require(set(train["question_id"]).isdisjoint(test["question_id"]), "Train/test ID overlap")
    print(f"Train: {len(train)} | Test: {len(test)}")
    predictions = get_predictions(train, test)
    outputs = evaluate(test, predictions)
    check_error_analysis(outputs["all_model_errors_pooled.csv"], required=args.check)
    save_or_check(outputs, args.check)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        sys.exit(f"FAIL: {exc}")
