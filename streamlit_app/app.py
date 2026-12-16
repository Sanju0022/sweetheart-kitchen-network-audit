"""Sweetheart Kitchen - The Network Audit
DSA Final Project, MAIB.
Mahi Chopra (Data Lead), Shirley (Network Analyst), Sanjay Seemakurti (Routing
Analyst), Pruthviraj (Investment Analyst), Apurba Dash (Integration & Business Lead).

Run with:  streamlit run app.py
"""
import streamlit as st

import tab1_network
import tab2_coverage
import tab3_investment
import tab4_working
from data_loader import (DATA_NOTE, load_times, build_graph, connectivity,
                         dfs_order, rejected_by_threshold)

st.set_page_config(page_title="Sweetheart Kitchen - Network Audit",
                   page_icon="🗺️", layout="wide")

st.title("Sweetheart Kitchen - The Network Audit")
st.caption("Seven cloud kitchens across Dubai and Sharjah. Which corridors should we run, "
           "who can the hub reach within the promise, and where should the upgrade "
           "money go so no kitchen runs out of stock at peak?")

times = load_times()

with st.sidebar:
    st.header("Data and threshold")
    st.caption("Owner: Mahi Chopra (Data Lead)")
    threshold = st.slider(
        "Threshold X (minutes)", 10, 40, 31, 1, key="x",
        help="A direct corridor exists between two kitchens only if the drive "
             "is under X minutes.")

    G = build_graph(times, threshold)
    ok, comps = connectivity(G)
    n = G.number_of_edges()

    st.metric("Corridors surviving", f"{n} of 21",
              "inside the 10-14 rule" if 10 <= n <= 14 else "outside the 10-14 rule",
              delta_color="normal" if 10 <= n <= 14 else "inverse")
    if ok:
        st.success("Network is connected (DFS reaches all 7)")
    else:
        st.error(f"Split into {len(comps)} parts")
        for c in comps:
            st.caption(" - " + ", ".join(c))
    st.caption("DFS from Business Bay (neighbours alphabetical): "
               + " -> ".join(dfs_order(G, "Business Bay")))

    with st.expander("Not a corridor at this X"):
        st.dataframe(rejected_by_threshold(times, threshold),
                     width="stretch", hide_index=True)

    st.divider()
    st.caption(DATA_NOTE)

t1, t2, t3, t4 = st.tabs(["Tab 1 - Network", "Tab 2 - Coverage",
                          "Tab 3 - Investment", "Tab 4 - Our working"])
with t1:
    tab1_network.render(G, times, threshold)
with t2:
    hub, promise = tab2_coverage.render(G, times, threshold)
with t3:
    tab3_investment.render(G, hub, promise)
with t4:
    tab4_working.render(G, times, threshold, hub, promise)
