"""Tab 4 - Our working.  OWNER: Apurba Dash (Integration & Business Lead)

Our assumptions, the four hand-traces next to the dashboard's answer for the
same input, and who did what. Drop the scans into a traces/ folder with the
names below and they appear here.
"""
import os

import streamlit as st

from data_loader import ALPHA, DATA_NOTE, dfs_order

TRACES = [
    ("connectivity", "Connectivity check (DFS)", "Mahi Chopra", "Data Lead",
     "Walk from the hub with neighbours in alphabetical order, the visiting order, "
     "and the conclusion that all seven are reached."),
    ("kruskal", "Kruskal's table", "Shirley", "Network Analyst",
     "Every corridor sorted by minutes (ties in file order), each marked keep or reject, "
     "with 'would form a loop' against every rejection."),
    ("dijkstra", "Dijkstra table", "Sanjay Seemakurti", "Routing Analyst",
     "One row per iteration: tentative times to all seven, and the kitchen settled next "
     "(ties alphabetical)."),
    ("knapsack", "Knapsack grid", "Pruthviraj", "Investment Analyst",
     "The DP grid (rows = upgrades, columns = budget in AED 10,000 steps) with the "
     "traceback showing which upgrades were taken."),
]

TEAM = [("Mahi Chopra", "Data Lead", "The 21 drive times, the threshold X, the connectivity hand-trace"),
        ("Shirley", "Network Analyst", "Tab 1, the Kruskal hand-trace"),
        ("Sanjay Seemakurti", "Routing Analyst", "Tab 2, the Dijkstra hand-trace"),
        ("Pruthviraj", "Investment Analyst", "Tab 3, the upgrade costs, the knapsack hand-trace"),
        ("Apurba Dash", "Integration & Business Lead", "The merged app, this tab, the recommendation")]


def render(G, times, threshold, hub, promise):
    st.header("Tab 4 - Our working")
    st.caption("Owner: Apurba Dash (Integration & Business Lead)")

    ts = times["Minutes"].astype(int).tolist()
    below, above = [m for m in ts if m < threshold], [m for m in ts if m >= threshold]
    xlo = max(below) + 1 if below else threshold
    xhi = min(above) if above else threshold
    n = G.number_of_edges()

    st.subheader("Our assumptions")
    st.caption(DATA_NOTE)
    st.markdown(f"**Threshold X = {threshold} minutes.** Facts: {n} corridors, "
                f"{'connected' if len(dfs_order(G, hub)) == len(ALPHA) else 'not connected'}; "
                f"any X from {xlo} to {xhi} gives exactly the same network.")
    st.text_area("Why this X? (in your own words)", key="why_x",
                 placeholder="The business reason for this threshold, not just the numbers.")
    st.markdown(f"**Hub {hub}, promise {promise} minutes** (both set on Tab 2).")
    st.text_area("Why this hub and this promise? (in your own words)", key="why_promise",
                 placeholder="What would a customer expect, and why this kitchen as the hub?")
    st.caption("Upgrade costs and benefits: our own estimates, listed with sources on Tab 3.")

    st.divider()
    st.subheader("The four hand-traces")
    st.caption(f"Each trace is written on paper by the person named on it, then checked against "
               f"the dashboard on the same input (X = {threshold}, hub = {hub}, promise = {promise}).")

    for key, title, owner, role, what in TRACES:
        with st.expander(f"{title} - {owner} ({role})", expanded=False):
            img = next((p for p in (f"traces/{key}.jpg", f"traces/{key}.jpeg",
                                    f"traces/{key}.png") if os.path.exists(p)), None)
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("**Hand-trace**")
                if img:
                    st.image(img, width="stretch")
                else:
                    st.warning(f"Missing. Save the scan as traces/{key}.jpg")
                    st.caption(what)
            with c2:
                st.markdown("**Dashboard, same input**")
                shot = next((p for p in (f"traces/{key}_dashboard.jpg",
                                         f"traces/{key}_dashboard.png")
                             if os.path.exists(p)), None)
                if shot:
                    st.image(shot, width="stretch")
                else:
                    st.warning(f"Missing. Save as traces/{key}_dashboard.jpg")
            st.text_input("Do they agree? If not, why?", key=f"agree_{key}",
                          placeholder="One line, in your own words.")

    st.divider()
    st.subheader("Who did what")
    st.dataframe([{"Member": m, "Role": r, "Produced": p} for m, r, p in TEAM],
                 width="stretch", hide_index=True)
