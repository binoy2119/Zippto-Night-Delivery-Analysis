# Zippto Night Owl

Source code for a Streamlit dashboard that explores delivery outcomes, unit economics, experiment readouts, and city/store/day drill-downs.

## Public repository contents

The repository includes the generated dashboard bundle in `streamlit_data/`, so the public Streamlit app can display its results. It contains aggregates only, not raw orders or direct customer/order identifiers. Store-day cells with fewer than five distinct customers are suppressed; see `streamlit_data/manifest.json` for the export details.

The `analysis/` directory contains the analysis scripts, SQL, and aggregate answer output; its raw source inputs are excluded. This is not a formal differential-privacy guarantee. Dashboard metrics, store-level aggregates, and analysis results in this public repository are visible to anyone. Do not publish them unless you are authorized to disclose those results. Never publish raw order/customer records or credentials.

## Run locally with approved data

For the full local project, use Python 3.12:

```bash
python -m pip install -r requirements-data.txt
python scripts/export_streamlit_data.py
python -m streamlit run app.py
```

The exporter requires the local order ledger, customer and experiment-assignment inputs, cost configuration, and published experiment readouts. It regenerates the aggregate bundle in `streamlit_data/`; keep the raw inputs private.

The Streamlit app runs at `http://localhost:8501` and loads the checked-in aggregate bundle.

## Deployment

The public GitHub repository is deployed on Streamlit Community Cloud from branch `main` and `app.py`. The dashboard bundle is public along with the code. The root `requirements.txt` contains only the app runtime dependencies.

If the results should not be public, remove the aggregate bundle from the public repository and use an approved private repository and hosting environment with restricted viewer access.
