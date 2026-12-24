import numpy as np
import pandas as pd
from scipy.stats import norm, chi2_contingency, binomtest, t


def study(df, out):
    u = df("from users order by customer_id")
    g = (u.experiment_group == "free_delivery").to_numpy()

    def save(name, d):
        pd.DataFrame(d).to_csv(out / (name + ".csv"), index=False)

    def ratio(x, y=1, mask=g):
        # Influence functions from independent assigned users, including zero orders.
        x = np.asarray(x, float)
        y = np.broadcast_to(np.asarray(y, float), x.shape)

        def arm(a):
            m = x[a].mean() / y[a].mean()
            v = ((x[a] - m * y[a]) / y[a].mean()).var(ddof=1) / a.sum()
            return m, v

        a, v = arm(mask)
        b, w = arm(~mask)
        d = a - b
        se = np.sqrt(v + w)
        z = norm.ppf(0.975)
        return dict(
            free=a,
            control=b,
            delta=d,
            lo=d - z * se,
            hi=d + z * se,
            p=2 * norm.sf(abs(d / se)),
        )

    balance = []
    for name, x in dict(
        prior=u.prior,
        spend=u.prior_value,
        tenure=u.tenure,
        active=u.prior.gt(0),
        **pd.get_dummies(u.city).to_dict("series")
    ).items():
        x = x.astype(float)
        r = ratio(x)
        balance.append(
            dict(
                metric=name,
                **r,
                smd=r["delta"] / np.sqrt((x[g].var() + x[~g].var()) / 2)
            )
        )
    save("balance", balance)
    save(
        "randomization",
        [
            dict(
                free=g.sum(),
                control=(~g).sum(),
                srm=binomtest(g.sum(), len(g)).pvalue,
                city_p=chi2_contingency(pd.crosstab(g, u.city)).pvalue,
            )
        ],
    )
    n = u.nights
    effects = []
    for name, x, y in [
        ("Conversion pp", 100 * n.gt(0), 1),
        ("Orders/user", n, 1),
        ("Orders/buyer", n, n.gt(0)),
        ("Repeaters pp", 100 * n.ge(2), 1),
        ("Gross AOV", u.gross, n),
        ("Net AOV", u.net, n),
        ("CM/order", u.margin, n),
        ("CM/user", u.margin, 1),
        ("Variable/user", u.vcm, 1),
        ("Day orders/user", u.days_n, 1),
        ("All CM/user", u.total_cm, 1),
        ("All variable/user", u.total_cm - u.margin + u.vcm, 1),
    ]:
        effects.append(dict(metric=name, **ratio(x, y)))
    a, b = g, ~g
    se = np.sqrt(sum(n[k].var() / k.sum() / n[k].mean() ** 2 for k in [a, b]))
    lift = n[a].mean() / n[b].mean()
    save(
        "lift",
        [
            dict(
                lift=100 * (lift - 1),
                lo=100 * (lift * np.exp(-norm.ppf(0.975) * se) - 1),
                hi=100 * (lift * np.exp(norm.ppf(0.975) * se) - 1),
            )
        ],
    )
    save("effects", effects)
    w = (
        df("select customer_id,wk,count(*) n from night group by all")
        .pivot(index="customer_id", columns="wk", values="n")
        .reindex(index=u.customer_id, columns=range(1, 9))
        .fillna(0)
        .to_numpy()
    )
    assert (w.sum(1) == n).all()
    weekly = [
        dict(week=i + 1, orders=int(x.sum()), **ratio(x)) for i, x in enumerate(w.T)
    ]
    save("weekly", weekly)
    save(
        "novelty",
        [
            dict(period=k, **ratio(x))
            for k, x in [
                ("Early", w[:, :4].mean(1)),
                ("Late", w[:, 4:].mean(1)),
                ("Late minus early", w[:, 4:].mean(1) - w[:, :4].mean(1)),
            ]
        ],
    )
    buyer = n.gt(0).to_numpy()
    save(
        "day_cohorts",
        [
            dict(
                measure=k,
                **dict(
                    zip(
                        ["night_buyers", "others", "difference", "lo", "hi", "p"],
                        ratio(x, mask=buyer).values(),
                    )
                )
            )
            for k, x in [
                ("Before", u.prior),
                ("After", u.days_n),
                ("Change", u.days_n - u.prior),
            ]
        ],
    )
    # Rolling origins. Compare flat means with a straight trend, predicting 1-4 weeks ahead.
    y = w.sum(0)

    def predict(train, h, m):
        if m == "Trend":
            return np.polyval(
                np.polyfit(np.arange(len(train)), train, 1), len(train) + h - 1
            )
        return train[-int(m) :].mean()

    back = [
        dict(model=m, history=i, horizon=h, error=predict(y[:i], h, m) - y[i + h - 1])
        for m in ["1", "2", "4", "8", "Trend"]
        for i in range(4, 8)
        for h in range(1, 9 - i)
    ]
    save("backtest", back)
    score = (
        pd.DataFrame(back)
        .groupby("model")
        .error.apply(lambda x: x.abs().mean())
        .sort_values()
    )
    score.rename("mae").to_csv(out / "scores.csv")
    best = score.index[0]
    forecast = []
    for h in range(1, 5):
        mu = predict(y, h, best)
        if best == "Trend":
            x = np.arange(len(y))
            res = y - np.polyval(np.polyfit(x, y, 1), x)
            half = t.ppf(0.975, len(y) - 2) * np.sqrt(
                sum(res**2)
                / (len(y) - 2)
                * (
                    1
                    + 1 / len(y)
                    + (len(y) + h - 1 - x.mean()) ** 2 / sum((x - x.mean()) ** 2)
                )
            )
        else:
            z = y[-max(int(best), 2) :]
            half = (
                t.ppf(0.975, len(z) - 1) * z.std(ddof=1) * np.sqrt(1 + 1 / len(z))
                if best != "1"
                else t.ppf(0.975, len(y) - 2) * np.diff(y).std(ddof=1) * np.sqrt(h)
            )
        forecast.append(
            dict(
                monday=str((pd.Timestamp("2026-11-16") + pd.Timedelta(weeks=h)).date()),
                orders=mu,
                low=max(0, mu - half),
                high=mu + half,
                model=best,
            )
        )
    save("forecast", forecast)
    # Sensitivity to chance covariate imbalance, OLS with HC1 sandwich errors.
    X = np.column_stack(
        [
            np.ones(len(g)),
            g,
            u.prior,
            u.prior_value,
            u.tenure,
            u.prior.gt(0),
            pd.get_dummies(u.city, drop_first=True),
        ]
    ).astype(float)
    inv = np.linalg.inv(X.T @ X)
    adj = []
    for k, y in [
        ("Orders/user", n),
        ("Conversion pp", 100 * n.gt(0)),
        ("Variable/user", u.vcm),
        ("All variable/user", u.total_cm - u.margin + u.vcm),
    ]:
        beta = np.linalg.lstsq(X, y, rcond=None)[0]
        score = X * (np.asarray(y) - X @ beta)[:, None]
        err = np.sqrt(
            (inv @ score.T @ score @ inv)[1, 1] * len(g) / (len(g) - X.shape[1])
        )
        adj.append(
            dict(
                metric=k,
                delta=beta[1],
                lo=beta[1] - norm.ppf(0.975) * err,
                hi=beta[1] + norm.ppf(0.975) * err,
                p=2 * norm.sf(abs(beta[1] / err)),
            )
        )
    save("adjusted", adj)
