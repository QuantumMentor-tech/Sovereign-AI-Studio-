# Routing Score and Explanation (Step 44)

- **Score Range**: `0.0` to `100.0` (`routing_scores.py`).
- **Factors**: `capability_match` (20), `privacy_preference` (20), `locality_preference` (20), `availability` (10), `context_fit` (10), `resource_fit` (5), `cost_fit` (5), `user_preference` (5), `latency_expectation` (2.5), `confidence` (2.5).
- **Precedence**: Ineligible candidates always score `0.0`. Policy blocks cannot be overridden by score.
- **Explanations**: Concise `summary`, `primary_reasons`, `warning_codes`, and `candidates` list — never hidden classifier reasoning.
