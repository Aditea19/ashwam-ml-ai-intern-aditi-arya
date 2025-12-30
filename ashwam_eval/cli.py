import argparse
import json
import os

from .extractor import extract_from_journals, load_sample_predictions
from .matcher import match_objects
from .scorer import compute_prf, polarity_accuracy, bucket_accuracy, evidence_coverage_rate
from .schema import SemanticObject


def load_jsonl(path):
    with open(path, "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def to_semantic_object(obj: dict) -> SemanticObject:
    allowed_keys = {
        "domain",
        "evidence_span",
        "polarity",
        "intensity_bucket",
        "arousal_bucket",
        "time_bucket",
    }
    filtered = {k: v for k, v in obj.items() if k in allowed_keys}
    return SemanticObject(**filtered)


# -------- CORE LOGIC --------
def _run_core(data_dir: str, out_dir: str, predictions):
    os.makedirs(out_dir, exist_ok=True)

    journals = load_jsonl(os.path.join(data_dir, "journals.jsonl"))
    gold = load_jsonl(os.path.join(data_dir, "gold.jsonl"))

    total_tp = total_fp = total_fn = 0
    per_journal_results = []

    for journal in journals:
        journal_id = journal["journal_id"]
        text = journal["text"]

        gold_entry = next(g for g in gold if g["journal_id"] == journal_id)
        gold_objs = [to_semantic_object(obj) for obj in gold_entry["items"]]

        pred_entry = next(
            (p for p in predictions if p["journal_id"] == journal_id),
            {}
        )

        raw_preds = (
            pred_entry.get("objects")
            if "objects" in pred_entry
            else pred_entry.get("items", [])
        )

        pred_objs = [to_semantic_object(obj) for obj in raw_preds]

        matched, fp, fn = match_objects(pred_objs, gold_objs)

        tp = len(matched)
        fp_count = len(fp)
        fn_count = len(fn)

        total_tp += tp
        total_fp += fp_count
        total_fn += fn_count

        per_journal_results.append({
            "journal_id": journal_id,
            "tp": tp,
            "fp": fp_count,
            "fn": fn_count,
            "polarity_accuracy": polarity_accuracy(matched),
            "bucket_accuracy": bucket_accuracy(matched),
            "evidence_coverage_rate": evidence_coverage_rate(pred_objs, text),
        })

    summary = compute_prf(total_tp, total_fp, total_fn)

    with open(os.path.join(out_dir, "score_summary.json"), "w") as f:
        json.dump(summary, f, indent=2)

    with open(os.path.join(out_dir, "per_journal_scores.jsonl"), "w") as f:
        for row in per_journal_results:
            f.write(json.dumps(row) + "\n")


# -------- ORIGINAL MODE --------
def run(data_dir: str, out_dir: str):
    predictions = extract_from_journals(
        os.path.join(data_dir, "journals.jsonl")
    )
    _run_core(data_dir, out_dir, predictions)


# -------- VALIDATION MODE --------
def validate(data_dir: str, out_dir: str):
    predictions = load_sample_predictions(
        os.path.join(data_dir, "sample_predictions.jsonl")
    )
    _run_core(data_dir, out_dir, predictions)


def main():
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")

    run_parser = subparsers.add_parser("run")
    run_parser.add_argument("--data", required=True)
    run_parser.add_argument("--out", required=True)

    validate_parser = subparsers.add_parser("validate")
    validate_parser.add_argument("--data", required=True)
    validate_parser.add_argument("--out", required=True)

    args = parser.parse_args()

    if args.command == "run":
        run(args.data, args.out)
    elif args.command == "validate":
        validate(args.data, args.out)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
