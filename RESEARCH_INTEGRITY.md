# Research Integrity Status

This package intentionally does not contain a fabricated fitted model.

Grounded final ML configuration from the uploaded notebook:

- Logistic Regression
- `brand_normalized`, `component`, `vendor`
- `random_state=42`
- `class_weight="balanced"`
- `max_iter=5000`
- threshold `0.53`
- Cell 51 final test metrics: 0.9231 accuracy, 1.0000 precision, 0.8000 recall, 0.8889 F1, 1.0000 ROC-AUC.

The final fitted `final_pipeline` is created in the notebook runtime by Cell 51. The uploaded notebook does not contain a serialized model artifact, so the only safe route is a one-time export from that existing runtime.

Environmental reasoning follows the notebook's final qualitative useful-life-extension approach. No unsupported carbon numbers are generated.
