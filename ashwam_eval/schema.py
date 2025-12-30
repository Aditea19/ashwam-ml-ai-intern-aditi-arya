from dataclasses import dataclass
from typing import Optional, Literal

Domain = Literal["symptom", "food", "emotion", "mind"]
Polarity = Literal["present", "absent", "uncertain"]
IntensityBucket = Literal["low", "medium", "high", "unknown"]
ArousalBucket = Literal["low", "medium", "high", "unknown"]
TimeBucket = Literal["today", "last_night", "past_week", "unknown"]


@dataclass
class SemanticObject:
    """
    A single evidence-grounded semantic object extracted from a journal.

    All objects MUST be anchored to verbatim evidence spans from the source text.
    """

    domain: Domain
    evidence_span: str

    polarity: Polarity

    intensity_bucket: Optional[IntensityBucket] = None
    arousal_bucket: Optional[ArousalBucket] = None
    time_bucket: TimeBucket = "unknown"