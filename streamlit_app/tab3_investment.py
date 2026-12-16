"""Tab 3 - Investment.  OWNER: Pruthviraj (Investment Analyst)

Only kitchens that miss the service promise from the hub (Tab 2) get an
upgrade option. The 0/1 knapsack is written out by hand, one row per upgrade
and one column per AED 10,000 of budget, exactly like the hand-trace grid.
The greedy rule (best benefit per AED first) is shown beside it.
"""
import math

import pandas as pd
import streamlit as st

from data_loader import ALPHA
from tab2_coverage import dijkstra_with_log

UPGRADES_CSV = "upgrades.csv"
UNIT = 10_000          # one grid column = AED 10,000


def knapsack(costs, benefits, budget):
    """K[i][w] = best benefit using the first i upgrades with budget w (in units)."""
    n = len(costs)
    K = [[0] * (budget + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for w in range(budget + 1):
            if costs[i - 1] > w:
                K[i][w] = K[i - 1][w]                                   # cannot afford it
            else:
                K[i][w] = max(K[i - 1][w], benefits[i - 1] + K[i - 1][w - costs[i - 1]])  # leave vs take
    return K, K[n][budget]


def traceback(K, costs, names, budget):
    """Walk the table backwards: a cell that differs from the row above means 'taken'."""
    chosen, w = [], budget
    for i in range(len(costs), 0, -1):
        if K[i][w] != K[i - 1][w]:
            chosen.append(names[i - 1])
            w -= costs[i - 1]
    chosen.reverse()
    return chosen


def greedy(costs, benefits, names, budget):
    """Best benefit per AED first (ties keep alphabetical order). The manager's rule."""
    order = sorted(range(len(costs)), key=lambda i: -benefits[i] / costs[i])
    left, total, picks = budget, 0, []
    for i in order:
        if costs[i] <= left:
            left -= costs[i]
            total += benefits[i]
            picks.append(names[i])
    return total, picks, budget - left


def _lst(a):
    return "nothing" if not a else a[0] if len(a) == 1 else ", ".join(a[:-1]) + " and " + a[-1]


def render(G, hub, promise):
    st.header("Tab 3 - Investment")
    st.caption("Owner: Pruthviraj (Investment Analyst)")

    up = pd.read_csv(UPGRADES_CSV).set_index("Kitchen")
    basket = st.number_input("Average basket (AED)", 20, 200, 65, 5,
                             help="Benefit a year = recovered orders a year x average basket.")
    dist, _, _ = dijkstra_with_log(G, hub)

    rows = []
    for b in ALPHA:
        if b == hub:
            continue
        benefit_k = math.floor(up.loc[b, "OrdersPerYear"] * basket / 1000 + 0.5)   # AED '000
        rows.append({"Kitchen": b, "From hub (min)": None if dist[b] == math.inf else int(dist[b]),
                     "Status": "FAIL" if dist[b] > promise else "PASS",
                     "Upgrade": up.loc[b, "Upgrade"], "Cost AED": int(up.loc[b, "CostAED"]),
                     "Benefit AED/yr": benefit_k * 1000,
                     "Per AED": round(benefit_k * 1000 / up.loc[b, "CostAED"], 2)})
    items = [r for r in rows if r["Status"] == "FAIL"]

    st.subheader("Upgrade options")
    st.caption(f"From {hub} with a {promise}-minute promise (set on Tab 2), "
               f"{len(items)} kitchens fail, so {len(items)} upgrades are on offer. "
               "Kitchens that pass need no upgrade.")
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
    if not items:
        st.success("Every kitchen meets the promise, so there is nothing to fund. Tighten the promise on Tab 2.")
        return

    names = [r["Kitchen"] for r in items]
    costs = [r["Cost AED"] // UNIT for r in items]
    benefits = [r["Benefit AED/yr"] // 1000 for r in items]
    total_cost = sum(r["Cost AED"] for r in items)

    budget_aed = st.slider("Budget (AED)", 0, 300_000, 100_000, UNIT, key="budget",
                           help="Steps of AED 10,000: one column of the knapsack grid.")
    B = budget_aed // UNIT

    K, best = knapsack(costs, benefits, B)
    chosen = traceback(K, costs, names, B)
    spent = sum(costs[names.index(c)] for c in chosen) * UNIT
    g_total, g_picks, g_spent = greedy(costs, benefits, names, B)
    gap = (best - g_total) * 1000

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Optimal benefit (DP)", f"AED {best * 1000:,}/yr", f"spends AED {spent:,}", delta_color="off")
    c2.metric("Greedy benefit", f"AED {g_total * 1000:,}/yr", f"spends AED {g_spent * UNIT:,}", delta_color="off")
    c3.metric("Greedy loses", f"AED {gap:,}/yr", delta_color="off")
    c4.metric("Payback (DP plan)", f"{spent / (best * 1000) * 12:.1f} months" if best else "-",
              "on revenue", delta_color="off")

    a, b = st.columns(2)
    with a:
        st.markdown("**Dynamic programming funds**")
        st.write("\n".join(f"- {c}" for c in chosen) if chosen else "_nothing fits this budget_")
    with b:
        st.markdown("**Greedy funds**")
        st.write("\n".join(f"- {c}" for c in g_picks) if g_picks else "_nothing fits this budget_")

    if budget_aed >= total_cost:
        st.info(f"AED {budget_aed:,} funds every upgrade (AED {total_cost:,}), so there is no choice to make.")
    elif gap > 0:
        st.warning(f"With AED {budget_aed:,}, fund **{_lst(chosen)}** for AED {best * 1000:,} a year. "
                   f"Greedy funds {_lst(g_picks)} and gets AED {g_total * 1000:,}: "
                   f"**AED {gap:,} a year less**.")
    else:
        st.success(f"With AED {budget_aed:,}, fund **{_lst(chosen)}** for AED {best * 1000:,} a year. "
                   "Greedy agrees at this budget; the table below shows budgets where it does not.")

    with st.expander("Where do greedy and DP disagree?"):
        diff = []
        for bud in range(0, 31):
            _, bb = knapsack(costs, benefits, bud)
            gt, _, _ = greedy(costs, benefits, names, bud)
            if bb != gt:
                diff.append({"Budget AED": bud * UNIT, "Optimal AED/yr": bb * 1000,
                             "Greedy AED/yr": gt * 1000, "Greedy loses": (bb - gt) * 1000})
        st.caption(f"Greedy falls short at {len(diff)} of the 31 budgets from AED 0 to 300,000.")
        if diff:
            st.dataframe(diff, width="stretch", hide_index=True)

    with st.expander("The knapsack grid (answer key for the hand-trace)", expanded=True):
        st.caption("Rows = upgrades considered so far (alphabetical). Columns = budget in AED 10,000 "
                   "units. Cells = best benefit in AED '000 a year.")
        grid = pd.DataFrame([[K[i][w] for w in range(B + 1)] for i in range(len(names) + 1)],
                            index=["(none)"] + [f"{n} ({c} -> {bn})" for n, c, bn in zip(names, costs, benefits)],
                            columns=[str(w) for w in range(B + 1)])
        st.dataframe(grid, width="stretch")

    with st.expander("How each upgrade was costed"):
        st.dataframe(up.reset_index()[["Kitchen", "Upgrade", "CostAED", "WhereTheCostComesFrom",
                                       "OrdersPerYear", "Reasoning"]],
                     width="stretch", hide_index=True)
        st.caption("These are our own estimates, not measured data. Each has a source and a reason; "
                   "edit upgrades.csv to change them.")
