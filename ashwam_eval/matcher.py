from typing import List, Tuple
from .schema import SemanticObject


def evidence_overlap(span_a: str, span_b: str) -> bool:
    """
    Checks whether two evidence spans overlap.
    Conservative rule: one span must be a substring of the other.
    """
    a = span_a.lower()
    b = span_b.lower()
    return a in b or b in a


def match_objects(
    predicted: List[SemanticObject],
    gold: List[SemanticObject],
) -> Tuple[List[Tuple[SemanticObject, SemanticObject]],
           List[SemanticObject],
           List[SemanticObject]]:
    """
    Matches predicted objects to gold objects using:
    - domain match
    - evidence span overlap

    Returns:
    - matched pairs (TP candidates)
    - unmatched predicted (FP)
    - unmatched gold (FN)
    """

    matched = []
    used_gold = set()

    for pred in predicted:
        found_match = False

        for idx, gold_obj in enumerate(gold):
            if idx in used_gold:
                continue

            if pred.domain != gold_obj.domain:
                continue

            if evidence_overlap(pred.evidence_span, gold_obj.evidence_span):
                matched.append((pred, gold_obj))
                used_gold.add(idx)
                found_match = True
                break

        if not found_match:
            pass  # will count as FP later

    unmatched_pred = [
        p for p in predicted
        if p not in [pair[0] for pair in matched]
    ]

    unmatched_gold = [
        g for i, g in enumerate(gold)
        if i not in used_gold
    ]

    return matched, unmatched_pred, unmatched_gold
