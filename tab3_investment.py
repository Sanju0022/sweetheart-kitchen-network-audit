"""Tab 3 - Investment.  OWNER: [Investment Analyst name]

The knapsack is written out by hand, as the brief requires -- one row per
upgrade, one column per budget value. No library does this part.
"""
import pandas as pd
import streamlit as st

UPGRADES_CSV = "upgrades.csv"


def knapsack(costs, benefits, budget):
    """Classic 0/1 knapsack DP table. K[i][w] = best benefit using the first
    i upgrades with budget w. Returns the table and the best value."""
    n = len(costs)
    K = [[0] * (budget + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for w in range(budget + 1):
            if costs[i - 1] > w:
                K[i][w] = K[i - 1][w]              # cannot afford it
            else:
                leave = K[i - 1][w]
                take = benefits[i - 1] + K[i - 1][w - costs[i - 1]]
                K[i][w] = max(leave, take)
    return K, K[n][budget]


def traceback(K, costs, names, budget):
    """Walk the table backwards to find WHICH upgrades were chosen."""
    chosen, w = [], budget
    for i in range(len(costs), 0, -1):
        if K[i][w] != K[i - 1][w]:                 # different means it was taken
            chosen.append(names[i - 1])
            w -= costs[i - 1]
    chosen.reverse()
    return chosen


def greedy(costs, benefits, names, budget):
    """Best benefit-per-AED first. This is the rule a manager would use."""
    order = sorted(range(len(costs)), key=lambda i: benefits[i] / costs[i], reverse=True)
    left, total, picks = budget, 0, []
    for i in order:
        if costs[i] <= left:
            left -= costs[i]
            total += benefits[i]
            picks.append(names[i])
    return total, picks, budget - left


def render():
    st.header("Tab 3 - Investment")
    st.caption("Owner: [Investment Analyst name]")

    try:
        df = pd.read_csv(UPGRADES_CSV)
    except FileNotFoundError:
        st.error(f"{UPGRADES_CSV} not found.")
        return

    st.subheader("Upgrade options")
    st.caption("Costs and annual benefits in AED '000. Edit upgrades.csv to change them.")
    show = df.copy()
    show["Benefit per AED"] = (show["BenefitK"] / show["CostK"]).round(2)
    st.dataframe(show, use_container_width=True, hide_index=True)

    names = df["Upgrade"].tolist()
    costs = df["CostK"].astype(int).tolist()
    benefits = df["BenefitK"].astype(int).tolist()

    budget = st.slider("Budget (AED '000)", 0, int(sum(costs)), 100, 1)

    K, best = knapsack(costs, benefits, budget)
    chosen = traceback(K, costs, names, budget)
    spent = sum(costs[names.index(c)] for c in chosen)

    g_total, g_picks, g_spent = greedy(costs, benefits, names, budget)

    c1, c2, c3 = st.columns(3)
    c1.metric("Best annual benefit (DP)", f"AED {best * 1000:,.0f}", f"spends {spent} of {budget}")
    c2.metric("Greedy rule", f"AED {g_total * 1000:,.0f}", f"spends {g_spent} of {budget}")
    gap = (best - g_total) * 1000
    c3.metric("Greedy leaves on the table", f"AED {gap:,.0f}",
              delta_color="inverse" if gap else "off")

    a, b = st.columns(2)
    with a:
        st.markdown("**Dynamic programming funds**")
        st.write("\n".join(f"- {c}" for c in chosen) if chosen else "_nothing fits this budget_")
    with b:
        st.markdown("**Greedy funds**")
        st.write("\n".join(f"- {c}" for c in g_picks) if g_picks else "_nothing fits this budget_")

    if gap > 0:
        st.success(
            f"At AED {budget},000 the greedy rule costs the company "
            f"**AED {gap:,.0f} a year**. That is the value of solving this properly."
        )
    else:
        st.info(
            "At this budget greedy and the correct answer agree. Move the slider "
            "to find a budget where they differ -- the brief asks you to show one."
        )

    with st.expander("Where do greedy and DP disagree?"):
        rows = []
        for bud in range(0, int(sum(costs)) + 1):
            Kb, bestb = knapsack(costs, benefits, bud)
            gt, _, _ = greedy(costs, benefits, names, bud)
            if bestb != gt:
                rows.append({"Budget (AED '000)": bud, "DP": bestb, "Greedy": gt,
                             "Greedy loses": bestb - gt})
        if rows:
            st.caption(f"Greedy is wrong at {len(rows)} of the possible budgets.")
            st.dataframe(rows, use_container_width=True, hide_index=True)
        else:
            st.write("Greedy matches the DP at every budget for this upgrade list.")

    with st.expander("The DP table (same grid as the hand-trace)"):
        step = max(1, budget // 20)
        cols = list(range(0, budget + 1, step))
        grid = pd.DataFrame([[K[i][w] for w in cols] for i in range(len(names) + 1)],
                            index=["(none)"] + names, columns=[str(c) for c in cols])
        st.caption("Rows = upgrades considered so far. Columns = budget. "
                   "Cell = best annual benefit achievable.")
        st.dataframe(grid, use_container_width=True)
