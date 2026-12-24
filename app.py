from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from chat import ask


ROOT = Path(__file__).resolve().parent
CITIES = ["Bengaluru", "Mumbai", "Gurugram", "Hyderabad"]
HOUR_BANDS = {
    "00:00–02:00": "00-02",
    "02:00–04:00": "02-04",
    "06:00–12:00": "06-12",
    "12:00–18:00": "12-18",
    "18:00–24:00": "18-24",
}
NIGHT = "#FFB547"
DAY = "#8195DE"
PROFIT = "#3ED9B8"
LOSS = "#FF6B6B"
TEXT = "#EEF0FF"
MUTED = "#A7B1D0"
SURFACE = "#1E2752"
BACKGROUND = "#141B3D"

st.set_page_config(
    page_title="Zippto Night Owl | Delivery economics",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@500;600;700&family=IBM+Plex+Sans:wght@400;500;600;700&display=swap');
    :root {
      --night-bg: #141B3D;
      --night-surface: #1E2752;
      --night-border: #344064;
      --night-text: #EEF0FF;
      --night-muted: #A7B1D0;
      --night-amber: #FFB547;
      --night-teal: #3ED9B8;
      --night-coral: #FF6B6B;
    }
    html, body, [class*="css"] {
      font-family: "IBM Plex Sans", sans-serif;
      font-variant-numeric: tabular-nums;
    }
    [data-testid="stAppViewContainer"], .stApp {
      background: var(--night-bg);
      color: var(--night-text);
    }
    [data-testid="stHeader"] { background: rgba(20, 27, 61, .92); }
    [data-testid="stToolbar"], #MainMenu, footer { visibility: hidden; }
    .block-container {
      max-width: 1460px;
      padding: 1.6rem clamp(1rem, 3vw, 2.7rem) 3rem;
    }
    h1, h2, h3, h4 {
      color: var(--night-text);
      font-family: "Bricolage Grotesque", "IBM Plex Sans", sans-serif;
      letter-spacing: -.035em;
    }
    h1 { font-size: clamp(2rem, 3.6vw, 3.3rem) !important; line-height: 1.02 !important; }
    h2 { font-size: clamp(1.55rem, 2.8vw, 2.1rem) !important; }
    p, label, span, small { color: inherit; }
    [data-testid="stMarkdownContainer"] p { color: var(--night-muted); }
    .brandline {
      color: var(--night-amber);
      font-size: .78rem;
      font-weight: 600;
      letter-spacing: .12em;
      text-transform: uppercase;
      margin-bottom: .7rem;
    }
    .hero-copy { max-width: 610px; padding: .8rem 0 .4rem; }
    .hero-copy h1 { margin: .3rem 0 1rem; }
    .hero-copy h1 span { color: var(--night-amber); }
    .hero-copy .lede { color: var(--night-muted); font-size: 1.05rem; max-width: 37rem; }
    .hero-margin {
      display: flex; align-items: stretch; gap: 1.25rem; margin: 1.5rem 0 .7rem;
    }
    .hero-margin-item { min-width: 135px; }
    .hero-margin-label { color: var(--night-muted); font-size: .82rem; display: block; }
    .hero-margin-value { display: block; font-size: 1.7rem; font-weight: 700; margin: .2rem 0; }
    .hero-margin-note { color: var(--night-muted); font-size: .76rem; }
    .tone-loss { color: var(--night-coral) !important; }
    .tone-profit { color: var(--night-teal) !important; }
    .tone-amber { color: var(--night-amber) !important; }
    .hero-separator { width: 1px; background: var(--night-border); }
    .section-kicker {
      color: var(--night-amber);
      font-size: .73rem;
      font-weight: 600;
      letter-spacing: .1em;
      text-transform: uppercase;
      margin: 0 0 .3rem;
    }
    .filter-heading {
      border-top: 1px solid var(--night-border);
      color: var(--night-muted);
      font-size: .76rem;
      margin: 1rem 0 .35rem;
      padding-top: .8rem;
    }
    [data-testid="stMetric"] {
      background: transparent;
      border: 0;
      border-top: 2px solid var(--night-border);
      border-radius: 0;
      padding: .8rem .45rem .3rem;
    }
    [data-testid="stMetricLabel"] { color: var(--night-muted) !important; font-size: .78rem; }
    [data-testid="stMetricValue"] { color: var(--night-text) !important; font-size: clamp(1.2rem, 2vw, 1.65rem); }
    [data-testid="stMetricDelta"] { color: var(--night-muted) !important; }
    [data-baseweb="select"] > div {
      background: var(--night-surface);
      border-color: var(--night-border);
      color: var(--night-text);
    }
    [data-testid="stTabs"] [data-baseweb="tab-list"] {
      gap: .4rem; border-bottom: 1px solid var(--night-border);
    }
    [data-testid="stTabs"] button[role="tab"] {
      color: var(--night-muted); border-radius: 0; padding: .7rem .9rem;
    }
    [data-testid="stTabs"] button[aria-selected="true"] {
      color: var(--night-amber);
      border-bottom: 2px solid var(--night-amber);
    }
    [data-testid="stDataFrame"], [data-testid="stTable"] {
      border: 1px solid var(--night-border);
      border-radius: 8px;
    }
    [data-testid="stChatMessage"] {
      background: var(--night-surface);
      border: 1px solid var(--night-border);
    }
    [data-testid="stChatInput"] textarea {
      background: var(--night-surface);
      color: var(--night-text);
    }
    .tower-caption { color: var(--night-muted); font-size: .8rem; margin-top: -.4rem; }
    .tower-readout {
      border-top: 1px solid var(--night-border);
      margin-top: .4rem;
      padding-top: .4rem;
    }
    .tower-readout strong { color: var(--night-text); display: block; font-size: .8rem; }
    .tower-readout span, .tower-readout small { color: var(--night-muted); font-size: .73rem; }
    hr { border-color: var(--night-border); margin: .75rem 0; }
    .lift-number { color: var(--night-teal); font-size: 1.6rem; font-weight: 700; }
    .footnote {
      border-top: 1px solid var(--night-border);
      color: var(--night-muted);
      font-size: .78rem;
      margin-top: 2rem;
      padding-top: .9rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def _required_files():
    return [
        ROOT / "streamlit_data" / "filter_summary.csv",
        ROOT / "streamlit_data" / "order_metrics.csv",
        ROOT / "streamlit_data" / "store_daily.csv",
        ROOT / "streamlit_data" / "assignment_populations.csv",
        ROOT / "streamlit_data" / "experiment_weekly.csv",
        ROOT / "streamlit_data" / "experiment_effects.csv",
        ROOT / "streamlit_data" / "experiment_lift.csv",
    ]


missing_files = [path.relative_to(ROOT) for path in _required_files() if not path.is_file()]
if missing_files:
    st.markdown('<div class="section-kicker">Source-only preview</div>', unsafe_allow_html=True)
    st.title("Night delivery, in focus.")
    st.info(
        "The dashboard is live, but its data is not connected. No KPIs, charts, "
        "or experiment results are being shown."
    )
    st.caption(
        "This public deployment intentionally contains no business data. "
        "Connect an approved private aggregate bundle to enable the dashboard."
    )
    st.stop()


@st.cache_data
def load_data():
    data_dir = ROOT / "streamlit_data"
    filter_summary = pd.read_csv(data_dir / "filter_summary.csv")
    order_metrics = pd.read_csv(data_dir / "order_metrics.csv")
    store_daily = pd.read_csv(data_dir / "store_daily.csv")
    populations = pd.read_csv(data_dir / "assignment_populations.csv")
    for column in [
        "wk",
        "orders",
        "gmv",
        "net_gmv",
        "refunded",
        "cm_sum",
        "on_time_orders",
        "tower_cm_sum",
    ]:
        order_metrics[column] = pd.to_numeric(order_metrics[column], errors="coerce")
    order_metrics["wk"] = order_metrics["wk"].astype(int)
    for column in [
        "wk",
        "orders",
        "gmv",
        "net_gmv",
        "refunded",
        "cm_sum",
        "on_time_orders",
    ]:
        store_daily[column] = pd.to_numeric(store_daily[column], errors="coerce")
    store_daily["wk"] = store_daily["wk"].astype(int)
    populations["users"] = pd.to_numeric(populations["users"], errors="coerce")
    return (
        filter_summary,
        order_metrics,
        store_daily,
        populations,
        pd.read_csv(data_dir / "experiment_weekly.csv"),
        pd.read_csv(data_dir / "experiment_effects.csv"),
        pd.read_csv(data_dir / "experiment_lift.csv"),
    )


def format_indian(value, digits=0):
    text = f"{abs(float(value)):.{digits}f}"
    whole, separator, fraction = text.partition(".")
    if len(whole) > 3:
        last = whole[-3:]
        prefix = whole[:-3]
        groups = []
        while prefix:
            groups.insert(0, prefix[-2:])
            prefix = prefix[:-2]
        whole = ",".join(groups + [last])
    return whole + (separator + fraction if separator else "")


def rupees(value, digits=0):
    return f"₹{format_indian(value, digits)}"


def signed_rupees(value, digits=2):
    if pd.isna(value):
        return "—"
    sign = "−" if value < 0 else "+"
    return f"{sign}₹{format_indian(value, digits)}"


def week_label(week):
    return f"Week {int(week)}"


def metric_value(frame, metric):
    if frame.empty:
        return None
    orders_count = float(frame["orders"].sum())
    if orders_count == 0:
        return None
    if metric == "Orders":
        return orders_count
    if metric == "GMV":
        return float(frame["gmv"].sum())
    if metric == "AOV":
        return float(frame["gmv"].sum() / orders_count)
    if metric == "Margin / order":
        return float(frame["cm_sum"].sum() / orders_count)
    return float(frame["on_time_orders"].sum() / orders_count * 100)


def apply_filters(order_metrics, city, week, group, hour_band=None):
    result = order_metrics
    if city != "All":
        result = result[result["city"] == city]
    if week != "All":
        result = result[result["wk"] == int(week)]
    if group != "All":
        result = result[result["experiment_group"] == group]
    if hour_band is not None:
        result = result[result["hour_band"] == hour_band]
    return result


def summary_for(filter_summary, city, week, group, hour_filter):
    selected = filter_summary[
        (filter_summary["city"] == city)
        & (filter_summary["week"] == str(week))
        & (filter_summary["experiment_group"] == group)
        & (filter_summary["hour_filter"] == hour_filter)
    ]
    return selected.iloc[0] if not selected.empty else None


filter_summary, order_metrics, store_daily, populations, weekly_readout, effects_readout, lift_readout = load_data()
weeks = sorted(int(value) for value in order_metrics["wk"].dropna().unique())
week_options = ["All"] + weeks
week_labels = {"All": "All weeks"}
week_labels.update({week: f"Week {week} · {week_label(week)}" for week in weeks})

for key, default in [
    ("city_filter", "All"),
    ("hour_filter", "All hour bands"),
    ("week_filter", "All"),
    ("group_filter", "All"),
    ("trend_metric", "Orders"),
]:
    st.session_state.setdefault(key, default)

hero_slot = st.empty()
filter_slot = st.empty()
kpi_slot = st.empty()

with filter_slot.container():
    st.markdown('<div class="filter-heading">Explore · filter the delivery ledger</div>', unsafe_allow_html=True)
    filter_columns = st.columns([1, 1.2, 1, 1.2])
    city = filter_columns[0].selectbox("City", ["All"] + CITIES, key="city_filter", format_func=lambda value: "All cities" if value == "All" else value)
    selected_band = filter_columns[1].selectbox("Hour band", ["All hour bands"] + list(HOUR_BANDS), key="hour_filter")
    week = filter_columns[2].selectbox("Week", week_options, key="week_filter", format_func=lambda value: week_labels[value])
    group = filter_columns[3].selectbox(
        "Experiment group",
        ["All", "free_delivery", "control"],
        key="group_filter",
        format_func=lambda value: {"All": "All groups", "free_delivery": "Free delivery", "control": "Control"}[value],
    )
    st.markdown("<hr/>", unsafe_allow_html=True)

band_value = HOUR_BANDS.get(selected_band)
hour_filter = band_value or "All"
filtered = summary_for(filter_summary, city, week, group, hour_filter)
context = apply_filters(order_metrics, city, week, group)
tower_context = apply_filters(order_metrics, "All", week, group)

night_context = context[context["hour_band"].isin(["00-02", "02-04"])]
day_context = context[context["hour_band"].isin(["06-12", "12-18", "18-24"])]
night_margin = metric_value(night_context, "Margin / order")
day_margin = metric_value(day_context, "Margin / order")

tower_rows = []
for city_name in CITIES:
    city_night = tower_context[
        (tower_context["city"] == city_name)
        & tower_context["hour_band"].isin(["00-02", "02-04"])
    ]
    night_orders = city_night["orders"].sum()
    tower_rows.append(
        {
            "city": city_name,
            "orders": int(night_orders),
            "margin": (
                city_night["tower_cm_sum"].sum() / night_orders
                if night_orders
                else None
            ),
        }
    )
towers = pd.DataFrame(tower_rows)
towers["margin_label"] = towers["margin"].map(
    lambda value: signed_rupees(value) if pd.notna(value) else "—"
)
with hero_slot.container():
    hero_left, hero_right = st.columns([1.15, 0.95], gap="large")
    with hero_left:
        st.markdown(
            f"""
            <div class="hero-copy">
              <div class="brandline">Zippto Night Owl · Delivery economics · India</div>
              <h1>Night delivery,<br><span>in focus.</span></h1>
              <p class="lede">Explore delivery outcomes by city and time of day. Use the filters and experiment tab to compare the data.</p>
              <div class="hero-margin">
                <div class="hero-margin-item">
                  <span class="hero-margin-label">Night · 00–04</span>
                  <span class="hero-margin-value {'tone-loss' if night_margin is not None and night_margin < 0 else 'tone-profit'}">{signed_rupees(night_margin)}</span>
                  <span class="hero-margin-note">per delivered order</span>
                </div>
                <div class="hero-separator"></div>
                <div class="hero-margin-item">
                  <span class="hero-margin-label">Day · 06–24</span>
                  <span class="hero-margin-value {'tone-loss' if day_margin is not None and day_margin < 0 else 'tone-profit'}">{signed_rupees(day_margin)}</span>
                  <span class="hero-margin-note">per delivered order</span>
                </div>
              </div>
              <span class="hero-margin-note">Contribution after rider, packaging and allocated store-night cost.</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with hero_right:
        st.markdown('<div class="section-kicker">Four cities · one night shift</div>', unsafe_allow_html=True)
        st.caption("Select a city in the filter bar to focus the dashboard.")
        tower_chart = (
            alt.Chart(towers)
            .mark_bar(size=48, cornerRadiusTopLeft=5, cornerRadiusTopRight=5)
            .encode(
                x=alt.X(
                    "city:N",
                    sort=CITIES,
                    title=None,
                    axis=alt.Axis(
                        labelAngle=-30,
                        labelAlign="right",
                        labelFontSize=10,
                        labelLimit=105,
                    ),
                ),
                y=alt.Y("orders:Q", title="Night orders", scale=alt.Scale(domainMin=0)),
                color=alt.Color(
                    "margin:Q",
                    scale=alt.Scale(domain=[-60, 0, 100], range=[LOSS, NIGHT, PROFIT]),
                    legend=None,
                ),
                opacity=alt.condition(
                    alt.datum.city == city, alt.value(1), alt.value(0.72)
                ) if city != "All" else alt.value(1),
                tooltip=[
                    alt.Tooltip("city:N", title="City"),
                    alt.Tooltip("orders:Q", title="Night orders", format=","),
                    alt.Tooltip("margin:Q", title="Margin / order", format="+.2f"),
                ],
            )
        )
        tower_labels = (
            alt.Chart(towers)
            .mark_text(dy=-10, fontSize=11, fontWeight=600, color=TEXT)
            .encode(
                x=alt.X("city:N", sort=CITIES),
                y=alt.Y("orders:Q"),
                text=alt.Text("margin_label:N"),
            )
        )
        st.altair_chart(
            (tower_chart + tower_labels).properties(height=250),
            width="stretch",
            theme=None,
        )
        st.markdown(
            '<div class="tower-caption">Tower height = night orders · colour = margin per order · values follow week and group only.</div>',
            unsafe_allow_html=True,
        )
        readout_columns = st.columns(2)
        for column, row in zip(readout_columns * 2, tower_rows):
            column.markdown(
                f'<div class="tower-readout"><strong>{row["city"]}</strong>'
                f'<span>{format_indian(row["orders"])} night orders · '
                f'{signed_rupees(row["margin"])} / order</span></div>',
                unsafe_allow_html=True,
            )

with kpi_slot.container():
    st.markdown('<div class="section-kicker">Selected delivery metrics</div>', unsafe_allow_html=True)
    if filtered is None:
        st.warning("No deliveries match these filters. Widen the week or hour range.")
    else:
        orders_count = int(filtered["orders"])
        kpis = st.columns(6)
        values = [
            ("Delivered orders", format_indian(orders_count)),
            ("Gross GMV", f"₹{filtered['gmv'] / 10_000_000:.2f} Cr"),
            ("Average order value", rupees(filtered["gmv"] / orders_count)),
            ("Margin per order", signed_rupees(filtered["cm_sum"] / orders_count)),
            ("Repeat customers", f"{filtered['repeat_rate'] * 100:.1f}%"),
            (
                "On time",
                f"{filtered['on_time_orders'] / orders_count * 100:.1f}%",
            ),
        ]
        for column, (label, value) in zip(kpis, values):
            column.metric(label, value)
        st.caption(
            f"Net GMV {rupees(filtered['net_gmv'], 2)} · "
            f"Contribution {rupees(filtered['cm_sum'], 2)} · "
            "Repeat means 2+ orders inside the current filter. "
            "Filter summaries and store-day cells below five customers are suppressed."
        )


st.markdown("---")
trends_tab, economics_tab, experiment_tab, drilldown_tab = st.tabs(
    ["01 · Trends", "02 · Unit economics", "03 · Experiment", "04 · Drill-down"]
)

with trends_tab:
    st.markdown('<div class="section-kicker">01 / Trends</div>', unsafe_allow_html=True)
    trend_title, metric_select = st.columns([3, 1])
    with trend_title:
        st.subheader("Night versus day")
        st.caption("Weekly delivery outcomes for the selected city, hour, week and group.")
    metric = metric_select.selectbox(
        "Measure",
        ["Orders", "GMV", "AOV", "Margin / order", "On time"],
        key="trend_metric",
    )
    trend_rows = []
    trend_weeks = [int(week)] if week != "All" else weeks
    trend_scope = apply_filters(order_metrics, city, week, group, band_value)
    for week_number in trend_weeks:
        week_rows = trend_scope[trend_scope["wk"] == week_number]
        for period, selection in [
            (
                "Night · 00–04",
                week_rows[week_rows["hour_band"].isin(["00-02", "02-04"])],
            ),
            (
                "Day · 06–24",
                week_rows[
                    week_rows["hour_band"].isin(["06-12", "12-18", "18-24"])
                ],
            ),
        ]:
            trend_rows.append(
                {
                    "week": week_number,
                    "label": week_label(week_number),
                    "period": period,
                    "value": metric_value(selection, metric),
                }
            )
    trend_data = pd.DataFrame(trend_rows)
    if not trend_data.empty and trend_data["value"].notna().any():
        trend_chart = (
            alt.Chart(trend_data)
            .mark_line(point=alt.OverlayMarkDef(filled=True, size=55), strokeWidth=2.5)
            .encode(
                x=alt.X("label:N", sort=[week_label(w) for w in trend_weeks], title=None),
                y=alt.Y(
                    "value:Q",
                    title=metric,
                    axis=alt.Axis(format=",.0f" if metric in ["Orders", "GMV"] else ".1f"),
                ),
                color=alt.Color(
                    "period:N",
                    scale=alt.Scale(
                        domain=["Night · 00–04", "Day · 06–24"],
                        range=[NIGHT, DAY],
                    ),
                    title=None,
                ),
                tooltip=[
                    alt.Tooltip("label:N", title="Week"),
                    alt.Tooltip("period:N", title="Window"),
                    alt.Tooltip("value:Q", title=metric, format=",.2f"),
                ],
            )
            .properties(height=330)
        )
        if metric == "Margin / order":
            baseline = alt.Chart(pd.DataFrame({"value": [0]})).mark_rule(
                color=MUTED, strokeDash=[4, 4]
            ).encode(y="value:Q")
            trend_chart = baseline + trend_chart
        st.altair_chart(trend_chart, width="stretch", theme=None)
    else:
        st.info("There is no weekly data for this selection. Try a wider hour or week range.")
    st.caption("Orders and financial measures use aggregate cells; margin keeps the original fixed-cost allocation.")

with economics_tab:
    st.markdown('<div class="section-kicker">02 / Unit economics</div>', unsafe_allow_html=True)
    st.subheader("Where the night works")
    st.caption("Contribution per delivered order by city and local delivery window.")
    heat_rows = apply_filters(order_metrics, "All", week, group, band_value)
    heat_values = []
    bands = list(HOUR_BANDS.values())
    band_names = list(HOUR_BANDS.keys())
    label_by_band = dict(zip(bands, ["00–02", "02–04", "06–12", "12–18", "18–24"]))
    for city_name in CITIES:
        for hour_band in bands:
            cell_rows = heat_rows[
                (heat_rows["city"] == city_name)
                & (heat_rows["hour_band"] == hour_band)
            ]
            cell_orders = cell_rows["orders"].sum()
            margin = (
                cell_rows["cm_sum"].sum() / cell_orders if cell_orders else None
            )
            heat_values.append(
                {
                    "city": city_name,
                    "band": label_by_band[hour_band],
                    "margin": margin,
                    "orders": int(cell_orders),
                    "label": signed_rupees(margin) if margin is not None else "—",
                }
            )
    heat_data = pd.DataFrame(heat_values)
    heat, bridge = st.columns([1.2, 1], gap="large")
    with heat:
        st.markdown("#### City × hour band")
        heatmap = (
            alt.Chart(heat_data)
            .mark_rect(stroke=BACKGROUND, strokeWidth=3, cornerRadius=5)
            .encode(
                x=alt.X("band:N", sort=["00–02", "02–04", "06–12", "12–18", "18–24"], title=None),
                y=alt.Y("city:N", sort=CITIES, title=None),
                color=alt.Color(
                    "margin:Q",
                    scale=alt.Scale(domain=[-60, 0, 140], range=[LOSS, NIGHT, PROFIT]),
                    legend=alt.Legend(title="Margin / order · ₹"),
                ),
                tooltip=[
                    alt.Tooltip("city:N", title="City"),
                    alt.Tooltip("band:N", title="Local time"),
                    alt.Tooltip("margin:Q", title="Margin / order", format="+.2f"),
                    alt.Tooltip("orders:Q", title="Orders", format=","),
                ],
            )
        )
        heat_labels = (
            alt.Chart(heat_data)
            .mark_text(color=TEXT, fontSize=11, fontWeight=600)
            .encode(
                x=alt.X("band:N", sort=["00–02", "02–04", "06–12", "12–18", "18–24"]),
                y=alt.Y("city:N", sort=CITIES),
                text="label:N",
            )
        )
        st.altair_chart((heatmap + heat_labels).properties(height=250), width="stretch", theme=None)
    with bridge:
        st.markdown("#### The night-to-day gap")
        if night_margin is None or day_margin is None:
            st.info("No night or day orders match these filters.")
        else:
            improvement = day_margin - night_margin
            bridge_data = pd.DataFrame(
                [
                    {
                        "step": "Night",
                        "bottom": min(0, night_margin),
                        "top": max(0, night_margin),
                        "label_y": max(0, night_margin),
                        "label": signed_rupees(night_margin),
                        "tone": LOSS,
                    },
                    {
                        "step": "Night → day",
                        "bottom": min(night_margin, day_margin),
                        "top": max(night_margin, day_margin),
                        "label_y": max(night_margin, day_margin),
                        "label": signed_rupees(improvement),
                        "tone": NIGHT,
                    },
                    {
                        "step": "Day",
                        "bottom": min(0, day_margin),
                        "top": max(0, day_margin),
                        "label_y": max(0, day_margin),
                        "label": signed_rupees(day_margin),
                        "tone": PROFIT,
                    },
                ]
            )
            bars = (
                alt.Chart(bridge_data)
                .mark_bar(size=54, cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
                .encode(
                    x=alt.X("step:N", sort=["Night", "Night → day", "Day"], title=None),
                    y=alt.Y("bottom:Q", title="Contribution / order · ₹"),
                    y2="top:Q",
                    color=alt.Color("tone:N", scale=None, legend=None),
                    tooltip=[
                        alt.Tooltip("step:N", title="Step"),
                        alt.Tooltip("label:N", title="Value"),
                    ],
                )
            )
            labels = (
                alt.Chart(bridge_data)
                .mark_text(dy=-9, color=TEXT, fontSize=11, fontWeight=600)
                .encode(
                    x=alt.X("step:N", sort=["Night", "Night → day", "Day"]),
                    y="label_y:Q",
                    text="label:N",
                )
            )
            zero = alt.Chart(pd.DataFrame({"zero": [0]})).mark_rule(color=MUTED).encode(y="zero:Q")
            st.altair_chart((zero + bars + labels).properties(height=250), width="stretch", theme=None)
            st.caption(f"Night {signed_rupees(night_margin)}  ·  Day {signed_rupees(day_margin)}")
    st.caption("All cities remain visible. The hour-band filter scopes the heatmap; the night/day comparison uses the full night and day windows.")

with experiment_tab:
    st.markdown('<div class="section-kicker">03 / Experiment</div>', unsafe_allow_html=True)
    st.subheader("Explore the delivery experiment")
    overall_lift = float(lift_readout.iloc[0]["lift"])
    lower_lift = float(lift_readout.iloc[0]["lo"])
    upper_lift = float(lift_readout.iloc[0]["hi"])
    lift_left, lift_right = st.columns([1, 3])
    with lift_left:
        st.markdown('<div class="section-kicker">Published overall lift</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="lift-number">+{overall_lift:.2f}%</div>', unsafe_allow_html=True)
        st.caption(f"95% CI · {lower_lift:.2f}% to {upper_lift:.2f}%")
    with lift_right:
        st.caption("Weekly night orders per 100 assigned users. Zero-order customers stay in the assignment denominator.")

    population_scope = populations
    if city != "All":
        population_scope = population_scope[population_scope["city"] == city]
    population_by_group = population_scope.groupby("experiment_group")["users"].sum().to_dict()
    experiment_scope = order_metrics[
        order_metrics["hour_band"].isin(["00-02", "02-04"])
    ]
    if city != "All":
        experiment_scope = experiment_scope[experiment_scope["city"] == city]
    if week != "All":
        experiment_scope = experiment_scope[experiment_scope["wk"] == int(week)]
    if group != "All":
        experiment_scope = experiment_scope[experiment_scope["experiment_group"] == group]

    experiment_weeks = [int(week)] if week != "All" else weeks
    rate_rows = []
    visible_groups = (
        ["free_delivery", "control"]
        if group == "All"
        else [group]
    )
    group_display = {"free_delivery": "Free delivery", "control": "Control"}
    for week_number in experiment_weeks:
        week_data = experiment_scope[experiment_scope["wk"] == week_number]
        for group_name in visible_groups:
            users = population_by_group.get(group_name, 0)
            count = week_data.loc[
                week_data["experiment_group"] == group_name, "orders"
            ].sum()
            rate_rows.append(
                {
                    "week": week_number,
                    "label": week_label(week_number),
                    "group": group_display[group_name],
                    "rate": count / users * 100 if users else None,
                }
            )
    rate_data = pd.DataFrame(rate_rows)
    experiment_rates, confidence = st.columns(2, gap="large")
    with experiment_rates:
        st.markdown("#### Orders per assigned user")
        st.caption("Night orders / 100 assigned users / week")
        if not rate_data.empty and rate_data["rate"].notna().any():
            rates_chart = (
                alt.Chart(rate_data)
                .mark_line(point=alt.OverlayMarkDef(filled=True, size=45), strokeWidth=2.2)
                .encode(
                    x=alt.X("label:N", sort=[week_label(w) for w in experiment_weeks], title=None),
                    y=alt.Y("rate:Q", title="Orders per 100 users"),
                    color=alt.Color(
                        "group:N",
                        scale=alt.Scale(
                            domain=["Free delivery", "Control"],
                            range=[NIGHT, DAY],
                        ),
                        title=None,
                    ),
                    tooltip=[
                        alt.Tooltip("label:N", title="Week"),
                        alt.Tooltip("group:N", title="Group"),
                        alt.Tooltip("rate:Q", title="Orders / 100 users", format=".3f"),
                    ],
                )
                .properties(height=280)
            )
            st.altair_chart(rates_chart, width="stretch", theme=None)
        else:
            st.info("There are no night orders for this experiment slice.")
    with confidence:
        st.markdown("#### Weekly lift with confidence band")
        st.caption("Free delivery minus control · per 100 assigned users")
        if city == "All" and group == "All":
            confidence_data = weekly_readout.copy()
            if week != "All":
                confidence_data = confidence_data[confidence_data["week"] == int(week)]
            confidence_data["label"] = confidence_data["week"].map(week_label)
            for column in ["delta", "lo", "hi"]:
                confidence_data[column] = confidence_data[column] * 100
            confidence_area = (
                alt.Chart(confidence_data)
                .mark_area(color=NIGHT, opacity=0.18)
                .encode(
                    x=alt.X("label:N", sort=[week_label(w) for w in experiment_weeks], title=None),
                    y=alt.Y("lo:Q", title="Lift per 100 users"),
                    y2="hi:Q",
                    tooltip=[
                        alt.Tooltip("label:N", title="Week"),
                        alt.Tooltip("lo:Q", title="Lower bound", format=".2f"),
                        alt.Tooltip("hi:Q", title="Upper bound", format=".2f"),
                    ],
                )
            )
            confidence_line = (
                alt.Chart(confidence_data)
                .mark_line(point=True, color=NIGHT, strokeWidth=2.2)
                .encode(
                    x=alt.X("label:N", sort=[week_label(w) for w in experiment_weeks], title=None),
                    y=alt.Y("delta:Q", title="Lift per 100 users"),
                    tooltip=[
                        alt.Tooltip("label:N", title="Week"),
                        alt.Tooltip("delta:Q", title="Lift", format="+.2f"),
                        alt.Tooltip("lo:Q", title="Lower bound", format=".2f"),
                        alt.Tooltip("hi:Q", title="Upper bound", format=".2f"),
                    ],
                )
            )
            zero_line = alt.Chart(pd.DataFrame({"zero": [0]})).mark_rule(
                color=MUTED, strokeDash=[4, 4]
            ).encode(y="zero:Q")
            st.altair_chart(
                (zero_line + confidence_area + confidence_line).properties(height=280),
                width="stretch",
                theme=None,
            )
        else:
            st.info("The source readout publishes confidence intervals for the overall experiment only. Filtered rates are descriptive.")

    st.markdown("#### Published experiment results")
    st.caption("Source readouts are shown as published and are not recomputed by dashboard filters.")

    def effect_value(value, metric, signed=False):
        if pd.isna(value):
            return "—"
        value = float(value)
        if "pp" in str(metric).lower():
            return f"{value:+.2f} pp" if signed else f"{value:.2f} pp"
        if "orders/" in str(metric).lower():
            return f"{value:+.3f}" if signed else f"{value:.3f}"
        return signed_rupees(value) if signed else rupees(value, 2)

    result_rows = []
    for row in effects_readout.to_dict(orient="records"):
        result_rows.append(
            {
                "Measure": row["metric"],
                "Free delivery": effect_value(row["free"], row["metric"]),
                "Control": effect_value(row["control"], row["metric"]),
                "Difference": effect_value(row["delta"], row["metric"], signed=True),
                "95% interval": (
                    f"{effect_value(row['lo'], row['metric'], signed=True)} to "
                    f"{effect_value(row['hi'], row['metric'], signed=True)}"
                ),
            }
        )
    st.dataframe(pd.DataFrame(result_rows), hide_index=True, width="stretch")

with drilldown_tab:
    st.markdown('<div class="section-kicker">04 / Drill-down</div>', unsafe_allow_html=True)
    st.subheader("Follow a city to the store-night")
    st.caption(
        "Choose a city in the filter bar, then select a store to inspect its daily totals. "
        "Store-day groups with fewer than five customers are suppressed."
    )
    city_scope = apply_filters(order_metrics, "All", week, group, band_value)
    city_summary = (
        city_scope.groupby("city", as_index=False)
        .agg(
            orders=("orders", "sum"),
            gmv=("gmv", "sum"),
            cm_sum=("cm_sum", "sum"),
            on_time_orders=("on_time_orders", "sum"),
        )
        .set_index("city")
        .reindex(CITIES)
        .reset_index()
    )
    city_summary["Margin / order"] = (
        city_summary["cm_sum"] / city_summary["orders"]
    ).map(signed_rupees)
    city_summary["Gross GMV"] = city_summary["gmv"].map(rupees)
    city_summary["On time"] = (
        city_summary["on_time_orders"] / city_summary["orders"] * 100
    ).map(lambda value: f"{value:.1f}%" if pd.notna(value) else "—")
    st.markdown("#### City overview")
    st.dataframe(
        city_summary[["city", "orders", "Gross GMV", "Margin / order", "On time"]].rename(
            columns={"city": "City", "orders": "Orders"}
        ),
        hide_index=True,
        width="stretch",
    )

    store_scope = apply_filters(store_daily, city, week, group, band_value)
    store_options = sorted(store_scope["store_id"].dropna().unique().tolist())
    st.markdown("#### Store → day")
    if not store_options:
        st.info("No stores match this selection. Widen the current filters.")
    else:
        store_id = st.selectbox("Store", store_options, key="drill_store")
        store_rows = store_scope[store_scope["store_id"] == store_id]
        store_orders = store_rows["orders"].sum()
        store_margin = (
            store_rows["cm_sum"].sum() / store_orders if store_orders else None
        )
        store_kpis = st.columns(3)
        store_kpis[0].metric("Visible orders", format_indian(store_orders))
        store_kpis[1].metric("Gross GMV", rupees(store_rows["gmv"].sum()))
        store_kpis[2].metric("Margin / order", signed_rupees(store_margin))
        daily = (
            store_rows.groupby("dt", as_index=False)
            .agg(
                orders=("orders", "sum"),
                gmv=("gmv", "sum"),
                cm_sum=("cm_sum", "sum"),
                on_time_orders=("on_time_orders", "sum"),
            )
            .sort_values("dt", ascending=False)
        )
        daily["Margin / order"] = (
            daily["cm_sum"] / daily["orders"]
        ).map(signed_rupees)
        daily["Gross GMV"] = daily["gmv"].map(rupees)
        daily["On time"] = (
            daily["on_time_orders"] / daily["orders"]
        ).map(lambda value: f"{value * 100:.1f}%")
        st.dataframe(
            daily[["dt", "orders", "Gross GMV", "Margin / order", "On time"]].rename(
                columns={"dt": "Delivery day", "orders": "Orders"}
            ),
            hide_index=True,
            width="stretch",
        )
        st.download_button(
            "Download daily breakdown",
            daily.to_csv(index=False).encode("utf-8"),
            file_name=f"zippto_{store_id}_daily.csv",
            mime="text/csv",
        )

st.markdown("---")
st.markdown('<div class="section-kicker">Ask the data</div>', unsafe_allow_html=True)
st.caption(
    "Ask one metric at a time. Try “night margin by city”, “net GMV by group”, "
    "“on time by hour” or “Mumbai repeat by week”. Answers use aggregate data and current filters."
)
chat_slot = st.container()
prompt = st.chat_input("Ask about delivered orders")
if prompt:
    st.session_state.setdefault("history", []).append(
        (
            prompt,
            ask(
                prompt,
                filter_summary,
                store_daily,
                {
                    "city": city,
                    "week": week,
                    "group": group,
                    "hour_filter": hour_filter,
                },
            ),
            f"Filters: {city} · {selected_band} · {week_labels[week]} · {group}",
        )
    )
with chat_slot:
    for question, answer, filter_label in st.session_state.get("history", [])[-10:]:
        st.chat_message("user").write(question)
        with st.chat_message("assistant"):
            st.caption(filter_label)
            st.markdown(answer)

st.markdown(
    '<div class="footnote">Zippto Night Owl · All amounts in INR · Local time IST · '
    'Source margins retain the supplied fixed-cost allocation.</div>',
    unsafe_allow_html=True,
)
