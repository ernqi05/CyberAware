# CyberAware — Monochrome | Streamlit integration
Developed by Kong Ern Qzhi

## Start locally (Windows / PowerShell)
Install Python 3.11 or 3.12, unzip the folder and open a terminal in it.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

If Python 3.12 is installed instead, use `py -3.12` in the first command. Open the localhost URL shown by Streamlit. No API key or raw YRBS workbook is required.

## Files
- `app.py`: Streamlit host and per-session prediction message handling.
- `frontend/index.html`: approved MobileFix UI, English, Simplified Chinese, Bahasa Melayu; custom component, no CDN.
- `inference.py`, `model_metadata.json`, `CatBoost_RO1_Selected_19Predictors.cbm`: original 9D inference, metadata and model (unchanged). SHA-256 is checked on load. The model is not retrained.
- `.streamlit/config.toml`: dark theme and usage-statistics setting.

## Before deployment
Use fictional responses for tests. Do not collect actual sensitive youth responses during public usability testing. The model is an academic proof of concept, not validated for Malaysian youth, not a safeguarding, screening or diagnostic tool. Its score is not a prospective individual risk percentage. A low score cannot exclude bullying. The 0.29 prototype threshold remains in the original inference metadata; no binary label is exposed in the UI. The research metrics are repeated internal validation metrics, not independent tests of the exported artifact.

On submission the questionnaire is transmitted to the Python server to compute the model score and TreeSHAP. The component replaces its request with an acknowledgement after inference. The app does not intentionally persist answers or results to disk or a database. Frontend result/answers clear on exit or restart; server result packet clears on acknowledgement. Hosting infrastructure and WebSocket/session behaviour still require privacy review. Do not promise absolute anonymity or zero logging. Do not record names, contact details or actual sensitive responses for UAT. Translations are draft research translations, not locally validated survey instruments. Grade equivalents remain approximate.

## Streamlit Community Cloud (after local testing)
1. Create a separate GitHub branch or repository and copy the contents of this folder (including `.streamlit` and the model). Do not upload the raw survey workbook or individual-level results.
2. Sign into https://share.streamlit.io/ and choose your repository/branch, main file `app.py`, Python 3.11 or 3.12.
3. Deploy, then verify live predictions, session isolation/clearing, language switching, mobile Safari/WhatsApp browser, support links, and the footer. Restrict access during testing. Publish only after supervisor and privacy review.

Official documentation: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy

## Verification performed in the development environment
- All 19 original questions and response-code dictionaries match the 9D metadata exactly.
- Real CatBoost 1.2.8 model loaded with checksum verification. Two synthetic complete response sets produced 56.196999% and 19.986689%. SHAP additivity passed; invalid code rejected; empty responses return no result.
- Chromium iframe harness (simulating Streamlit component messages) connected to the real Python inference function. A 19-question run with one skip produced 15.131788% with four displayed SHAP explanations. Changing language preserved selected answer and model score; restart cleared the UI; all skipped blocked submission.
- Three languages and four viewport widths (320, 390, 430, 1280) checked for primary page horizontal overflow; no JavaScript errors in the harness.
- Python syntax checked. Streamlit itself could not be installed in the development sandbox, so actual `streamlit run app.py`, host-level session isolation, iOS Safari/WhatsApp WebView and hosted deployment are NOT yet verified. No website has been published.
