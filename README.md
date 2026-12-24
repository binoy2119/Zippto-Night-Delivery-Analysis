# Zippto Night Owl

[Open the live Streamlit dashboard](https://zippto-night-delivery-analysis-k4irvhf5bgfbdbktngzikz.streamlit.app/) · [Review all 12 SQL answers](analysis/output/answers.md) · [Reproduce the analysis](analysis/README.md)

**Should Zippto keep offering free night delivery?** Across four cities, waiving the ₹25 fee increased night orders per assigned user by **14.85%**. It also reduced contribution by **₹12.73 per assigned user** before shared store costs. The extra orders did not cover the lost fees.

**Recommendation:** Restore the fee and test paid night delivery in Bengaluru before expanding. Test a smaller service area in Mumbai. In Hyderabad and Gurugram, first establish which staffing costs Zippto could actually save by reducing coverage.

## Why night delivery lost money

During the first eight weeks after launch, Zippto delivered **29,343 night orders**. Each earned ₹45.87 after variable costs, but keeping stores open added ₹70.23 per order. That left a loss of **₹24.36 per night order**, or **₹714,893** in total.

At the observed basket size and fee mix, an enabled store needed **50.1 orders per night** to break even. The average was **32.7**. All four cities recorded negative night contribution after store costs.

| Post-launch metric | Night | Day |
|---|---:|---:|
| Gross average order value | ₹475.08 | ₹575.30 |
| Contribution per order | −₹24.36 | +₹94.88 |
| Refunds as a share of gross merchandise value (GMV) | 2.72% | 1.81% |
| Delivered within the promised time | 80.31% | 66.58% |
| Promised delivery time | 15 min | 10 min |

The two on-time rates use different promises. At the same 10-minute threshold, only **28.35%** of night deliveries qualified.

## Explore the dashboard

1. Open **Trends** and compare weekly day and night orders. Change the measure to see how order volume relates to contribution.
2. Use **Unit economics** to investigate the cost of keeping stores open.
3. Open **Experiment** to compare the free-delivery group with the paid control group.
4. Use **Drill-down** to explore a city, store or day. In **Ask the data**, try `night margin by city` or `net GMV by group`.

The question box matches keywords to predefined calculations on filtered aggregates. It does not generate arbitrary SQL or predict the effect of a policy change.

## Data and methods

The source covers **3 August–22 November 2026**, with refund postings through 23 November. The launch comparison covers **28 September–22 November 2026** in Bengaluru, Mumbai, Gurugram and Hyderabad. All monetary values are in INR.

- **Clean the ledger.** DuckDB converts UTC timestamps to Indian Standard Time, standardizes city names, removes duplicate events and excludes test orders. Refunds are matched to the original delivery so they reduce GMV without adding a second order.
- **Calculate contribution.** Apply the goods margin rate to net GMV less discounts, add delivery fees, then subtract rider and packaging costs. Allocate overnight store costs across deliveries, retaining the cost of enabled stores even on nights with zero orders.
- **Evaluate the fee waiver.** Compare night orders per assigned user across randomized groups, including users who placed no orders. The estimated lift was 14.85% with a 95% confidence interval of 10.09% to 19.83%.
- **Check the results.** An independent pandas script checks delivery counts, city GMV, contribution and experiment rates against the DuckDB outputs.

The experiment randomized fees. It cannot tell us how customers would respond if night service ended. The next test should compare similar store areas with and without night coverage and track total contribution, daytime orders and retention.

## The 12 business questions

[See the exact queries and their saved results](analysis/output/answers.md). Q01, Q10 and Q11 cover the full source period. The remaining questions cover the eight weeks after launch.

| ID | Question | Result |
|---|---|---|
| Q01 | How many deliveries remained after cleaning? | 316,981 |
| Q02 | Which cities led on net GMV after refunds? | Bengaluru ₹32.12M, Mumbai ₹29.16M, Gurugram ₹17.02M, Hyderabad ₹16.82M |
| Q03 | What share of deliveries occurred at night? | 29,343 of 173,726 (16.89%) |
| Q04 | What was the gross average order value? | Night ₹475.08, day ₹575.30 |
| Q05 | How often did deliveries meet the promised time? | Night 80.31%, day 66.58% |
| Q06 | What was contribution per order? | Night −₹24.36, day +₹94.88 |
| Q07 | Which city had the lowest night contribution per order? | Hyderabad, −₹54.67 |
| Q08 | How many night buyers ordered at least twice at night? | 7,687 of 8,968 (85.72%) |
| Q09 | What share of GMV was refunded? | Night 2.72%, day 1.81% |
| Q10 | How many duplicate rows were removed? | 3,702 across all statuses |
| Q11 | How many raw timestamps were marked UTC? | 102,224 |
| Q12 | How did free delivery affect night orders per assigned user? | 0.746706 free vs 0.650129 paid, a 14.85% lift |

## Run the dashboard locally

Use Python 3.12. On macOS or Linux, run the following commands. The included aggregate data lets you open the dashboard without the private source files.

```bash
git clone https://github.com/binoy2119/Zippto-Night-Delivery-Analysis.git
cd Zippto-Night-Delivery-Analysis
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Run the city-margin regression test with:

```bash
python -m unittest discover -s tests -v
```

Open [localhost:8501](http://localhost:8501). On Windows, create the environment with `py -3.12 -m venv .venv` and activate it in PowerShell with `.venv\Scripts\Activate.ps1`.

## Repository guide

| Path | Purpose |
|---|---|
| `app.py` and `chat.py` | Streamlit interface and keyword-based questions |
| `streamlit_data/` | Aggregated data used by the deployed dashboard |
| `scripts/export_streamlit_data.py` | Rebuilds the public dashboard data from approved local inputs |
| `requirements.txt` and `requirements-data.txt` | Dashboard runtime and data export dependencies |
| [analysis/sql/build.sql](analysis/sql/build.sql) | Cleaned delivery ledger, cost allocation and experiment groups |
| [analysis/sql/answers.sql](analysis/sql/answers.sql) and [economics.sql](analysis/sql/economics.sql) | Business questions and contribution calculations |
| [analysis/run.py](analysis/run.py) and [study.py](analysis/study.py) | Report pipeline and statistical analysis |
| [analysis/verify.py](analysis/verify.py) | Independent checks against the source data |

### Reproduce the report

Follow the [analysis setup guide](analysis/README.md) in a separate Python environment. The full rebuild requires authorized source files in `analysis/data/`. The dashboard aggregates alone cannot reproduce the raw-data checks. Rebuilding the report and exporting the Streamlit data are separate steps.

### Privacy and AI assistance

The public dashboard uses aggregates and omits direct customer and order identifiers. The export suppresses store-day cells with fewer than five distinct customers. Keep raw inputs, order-level outputs and credentials out of GitHub.

AI assisted with drafting the SQL, Python analysis, dashboard and report. The saved queries, explicit cost assumptions and independent checks make the findings reviewable.
