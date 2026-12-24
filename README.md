# Zippto Night Owl

Source code for a Streamlit dashboard that explores delivery outcomes, unit economics, experiment readouts, and city/store/day drill-downs.

## Public repository contents

This repository is source-only. It intentionally excludes source datasets, generated aggregates, reports, and data-dependent test fixtures. The app cannot display results until an approved private data bundle is provided.

The exporter reads local project inputs and creates the aggregate files used by the dashboard. Those outputs can still contain sensitive business information; do not commit them to this public repository or deploy them without authorization.

## Run locally with approved data

Use Python 3.12:

```bash
python -m pip install -r requirements.txt
python scripts/export_streamlit_data.py
python -m streamlit run app.py
```

The exporter requires the local order ledger, customer and experiment-assignment inputs, cost configuration, and published experiment readouts. Keep those inputs and the generated `streamlit_data/` bundle private.

The Streamlit app runs at `http://localhost:8501`. If the private aggregate bundle is unavailable, the app reports which files are missing.

## Deployment

For a working deployment, use an approved private repository and a hosting environment with restricted viewer access. Include the generated aggregate bundle only after reviewing its contents and confirming authorization. Never publish raw order/customer records, credentials, or generated business metrics in this public repository.
