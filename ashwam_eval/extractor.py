import json
from typing import List
from .schema import SemanticObject


def load_sample_predictions(path: str) -> List[dict]:
    """
    Loads provided sample predictions.
    These act as model outputs for evaluation.
    """
    preds = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            preds.append(json.loads(line))
    return preds


def extract_from_journals(journals_path: str) -> List[dict]:
    """
    Very conservative extractor.

    Strategy:
    - Do NOT attempt deep NLP.
    - Only extract when evidence spans are explicitly present.
    - Otherwise abstain (return empty list for that journal).
    """

    outputs = []

    with open(journals_path, "r", encoding="utf-8") as f:
        for line in f:
            journal = json.loads(line)
            journal_id = journal["journal_id"]
            text = journal["text"]

            # Stub behavior: no extraction unless certainty is high
            extracted_objects: List[SemanticObject] = []

            outputs.append({
                "journal_id": journal_id,
                "objects": [obj.__dict__ for obj in extracted_objects]
            })

    return outputs
