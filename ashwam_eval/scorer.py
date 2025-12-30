from typing import List, Dict
from .schema import SemanticObject


def compute_prf(tp: int, fp: int, fn: int) -> Dict[str, float]:
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (
        2 * precision * recall / (precision + recall)
        if (precision + recall) > 0
        else 0.0
    )
    return {"precision": precision, "recall": recall, "f1": f1}


def polarity_accuracy(matched_pairs: List) -> float:
    if not matched_pairs:
        return 0.0

    correct = 0
    for pred, gold in matched_pairs:
        if pred.polarity == gold.polarity:
            correct += 1

    return correct / len(matched_pairs)


def bucket_accuracy(matched_pairs: List) -> float:
    """
    Compares intensity/arousal/time buckets where applicable.
    Only counts cases where both pred and gold have the same bucket type.
    """

    total = 0
    correct = 0

    for pred, gold in matched_pairs:
        # intensity bucket
        if pred.intensity_bucket and gold.intensity_bucket:
            total += 1
            if pred.intensity_bucket == gold.intensity_bucket:
                correct += 1

        # arousal bucket
        if pred.arousal_bucket and gold.arousal_bucket:
            total += 1
            if pred.arousal_bucket == gold.arousal_bucket:
                correct += 1

        # time bucket
        total += 1
        if pred.time_bucket == gold.time_bucket:
            correct += 1

    return correct / total if total > 0 else 0.0


def evidence_coverage_rate(
    predicted: List[SemanticObject], journal_text: str
) -> float:
    if not predicted:
        return 1.0  # vacuously true

    valid = 0
    text = journal_text.lower()

    for obj in predicted:
        if obj.evidence_span.lower() in text:
            valid += 1

    return valid / len(predicted)
