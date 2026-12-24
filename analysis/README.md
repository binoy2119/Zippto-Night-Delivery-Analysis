# Zippto report analysis

[Review all 12 queries and saved results](output/answers.md) alongside the answer key on page 3 of the report. This folder reproduces the original report analysis independently of the Streamlit app.

- [Build](sql/build.sql) prepares the order ledger and user groups.
- [Business questions](sql/answers.sql) contains Q01–Q12 in report order by question number.
- [Economics](sql/economics.sql) breaks down contribution.
- [Experiment](study.py) evaluates free delivery. [Verification](verify.py) checks key metrics independently.

## Local reproduction

Use Python 3.12 in a separate environment. From the repository root, enter this directory with `cd analysis`. Place the approved original inputs in a local `data/` folder. They are intentionally excluded from this public copy.

- `experiment_assignment.csv`
- `riders.csv`
- `customers.csv`
- `cost_sheet.json`
- `stores.csv`
- `orders.csv`
- `cost_rider_by_hour.csv`

```sh
python -m pip install -r requirements.txt
python run.py
python verify.py
```

The run regenerates local outputs, including order-level data. Keep those files private. Review only the aggregate results in `output/answers.md` for publication. The aggregate dashboard bundle alone cannot reproduce the raw-data audit.
