# Smart Laptop Repair vs Replacement Decision Support System

Evidence-Based Economic, Lifecycle and Environmental Decision Support.

## 1. What this project does

This Streamlit application converts the final validated CSE 407 notebook logic into a browser-based decision-support interface.

The final ML layer is:

- Logistic Regression
- `max_iter=5000`
- `class_weight="balanced"`
- `random_state=42`
- feature order: `brand_normalized`, `component`, `vendor`
- target: `0 = Replace`, `1 = Repair`
- frozen threshold: `0.53`

The final Cell 51 notebook metrics are:

- Accuracy: `0.9231`
- Precision: `1.0000`
- Recall: `0.8000`
- F1: `0.8889`
- ROC-AUC: `1.0000`

The notebook's final sustainability layer keeps ML, economic, lifecycle and qualitative environmental evidence separate. It does not invent carbon values.

## 2. Important model status

**The fitted model artifact is intentionally NOT included in this package yet.**

The notebook contains the code that fits `final_pipeline` in Cell 51, but the uploaded notebook does not contain a serialized `.joblib` artifact. Therefore this package does not create a fake or approximate model.

The deployed Streamlit application never trains the model.

## 3. Architecture

```text
Browser
  |
  v
Streamlit app.py
  |
  +--> frozen final_model.joblib
  |
  +--> static research CSVs
  |
  +--> deterministic ML + evidence decision engine
  |
  +--> optional Claude explanation layer
  |
  +--> HTML report
```

## 4. Local run

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

End users do not need Python. These commands are only for development.

## 5. Claude API key

Copy:

```text
.streamlit/secrets.toml.example
```

to:

```text
.streamlit/secrets.toml
```

Then replace the placeholder with your real Anthropic API key.

Never commit `secrets.toml`.

If Claude is unavailable, the app uses a deterministic local fallback explanation.

## 6. One-time Colab model export

The exact final fitted model is created by Cell 51 in the existing notebook runtime.

1. Upload the three original CSV files to Colab:
   - `CSE407_Survey_Form - Form Responses 1.csv`
   - `Vendor_Interview_Questionnaire_01.csv`
   - `Vendor_Interview_Questionnaire_02.csv`
2. Put all three directly in `/content/`.
3. Run the notebook through Cell 51 so that the existing `final_pipeline` is fitted and Cell 51 reports the final metrics.
4. Run `scripts/export_final_model_from_colab.py` in that same runtime.
5. It writes:

```text
/content/final_model.joblib
```

6. Download that file and place it here:

```text
laptop-decision-app/models/final_model.joblib
```

Do not change the threshold, features, model settings, or preprocessing.

## 7. Verification

The package includes:

```text
scripts/export_verification_test_from_colab.py
scripts/verify_final_model.py
```

In the same Cell 51 runtime, run the verification-test export helper. It writes:

```text
/content/verification_test.csv
```

Place that file at:

```text
data/verification_test.csv
```

Then run:

```bash
python scripts/verify_final_model.py
```

Expected:

```text
Accuracy  0.9231
Precision 1.0000
Recall    0.8000
F1        0.8889
ROC-AUC   1.0000
Threshold 0.53
```

If any metric differs beyond the script tolerance, the script prints a warning and exits with failure.

**Do not call the app production-ready until this verification passes.**

## 8. Research evidence

The package contains the original uploaded survey/vendor evidence as static files.

Missing or unverified evidence is displayed as:

- Not verified
- Insufficient evidence
- Environmental evidence not verified

The application does not fabricate carbon, energy, battery, transport or lifecycle-carbon numbers.

The notebook's lifecycle framework is 3 / 5 / 7 years.

## 9. UI inputs

The assessment screen asks for:

- Laptop brand
- Laptop model/name
- Laptop age / years used
- Problem/component
- Daily usage hours
- Optional repair cost
- Optional comparable replacement cost
- Optional replacement budget
- Optional research evidence source/vendor

Important: the final validated ML model uses only the three validated features: brand, component and vendor. Age, years used, daily usage, costs and budget are not silently added to the ML feature vector.

## 10. Final decision behavior

The deterministic decision layer follows the final notebook logic:

- low ML confidence → `MORE_INFORMATION_NEEDED`
- ML and complete economic evidence agree → that decision
- ML and complete economic evidence conflict → `MORE_INFORMATION_NEEDED`
- otherwise → ML decision

The ML prediction itself is never silently overwritten by the sustainability layer.

## 11. Sustainability explanation

When lifecycle evidence is available, the app explains the notebook's qualitative environmental reasoning:

repair can extend useful life and may delay replacement.

This is not a quantified carbon claim. No invented CO2e value is shown.

## 12. Tests

Run:

```bash
pytest -q
```

Model-specific verification requires the exported artifact and `verification_test.csv`.

## 13. Streamlit Community Cloud

Push the project to GitHub after the model verification step.

In Streamlit Community Cloud:

1. Create/select the GitHub repository.
2. Choose `app.py` as the main file.
3. Deploy.
4. In the app's Secrets settings, add:

```toml
ANTHROPIC_API_KEY = "your-real-key"
```

Do not put the key in GitHub.

The repository must contain the verified:

```text
models/final_model.joblib
```

before deployment.

## 14. Research limitations

- The final ML model uses only brand, component and vendor.
- Laptop age and daily usage are contextual, not ML features.
- Environmental reasoning is qualitative when based on useful-life extension.
- Missing research values remain unavailable.
- Cell 51's final test set contains 13 untouched cases.
- This is a research decision-support system, not a substitute for a professional repair diagnosis.
