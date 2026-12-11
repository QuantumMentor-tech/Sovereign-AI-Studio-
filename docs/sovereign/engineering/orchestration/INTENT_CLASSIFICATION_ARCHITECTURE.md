# Intent Classification Architecture (Step 44)

1. **Layer 1**: Deterministic input normalization and validation.
2. **Layer 2**: Deterministic static intent/subtype rule registry (`intent_registry.py`, `deterministic_classifier.py`).
3. **Layer 3**: Deterministic sensitivity and secret/path scanning (`sensitivity_assessment.py`).
4. **Layer 4**: Optional local-model classifier (`local_classifier.py`), strictly bounded to schema-validated fields and skipped if secret findings exist. External providers are never used for classification.
5. **Layer 5**: Conservative reconciliation (`classification_reconciliation.py`) preferring deterministic policy blocks and lowering confidence on disagreement.
