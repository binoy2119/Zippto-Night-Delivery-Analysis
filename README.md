# Zippto Night Owl

Source code for a Streamlit dashboard that explores delivery outcomes, unit economics, experiment readouts, and city/store/day drill-downs.

## Public repository contents

This repository is source-only. It intentionally excludes source datasets, generated aggregates, reports, and data-dependent test fixtures. The app cannot display results until an approved private data bundle is provided.

The exporter reads local project inputs and creates the aggregate files used by the dashboard. Those outputs can still contain sensitive business information; do not commit them to this public repository or deploy them without authorization.

## Run locally with approved data

For the full local project, use Python 3.12:

```bash
python -m pip install -r requirements-data.txt
python scripts/export_streamlit_data.py
python -m streamlit run app.py
```

The exporter requires the local order ledger, customer and experiment-assignment inputs, cost configuration, and published experiment readouts. Keep those inputs and the generated `streamlit_data/` bundle private.

The Streamlit app runs at `http://localhost:8501`. Without the private aggregate bundle, it shows a source-only preview and no KPIs, charts, or experiment results.

## Deployment

The public GitHub repository can be deployed as a source-only preview on Streamlit Community Cloud using branch `main` and `app.py`. It intentionally contains no data and will not show business results. The root `requirements.txt` contains only the app runtime dependencies.

For a working dashboard, use an approved private repository and a hosting environment with restricted viewer access. Include the generated aggregate bundle only after reviewing its contents and confirming authorization. Never publish raw order/customer records, credentials, or generated business metrics in this public repository.
