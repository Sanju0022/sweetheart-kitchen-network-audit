"""Sweetheart Kitchen - The Network Audit
DSA Final Project, MAIB.  Group: [group name]

Assembled by the Integration Lead from four separate tab files.
Run with:  streamlit run app.py
"""
import streamlit as st

import tab1_network
import tab2_coverage
import tab3_investment
import tab4_working
from data_loader import load_times, build_graph, connectivity, rejected_by_threshold

st.set_page_config(page_title="Sweetheart Kitchen - Network Audit",
                   page_icon="map", layout="wide")

st.title("Sweetheart Kitchen - The Network Audit")
st.caption("Seven cloud kitchens across Dubai and Sharjah. Which kitchens should hold shared "
           "inventory so no outlet runs out during peak hours?")

times = load_times()

with st.sidebar:
    st.header("Data and threshold")
    st.caption("Owner: [Data Lead name]")
    threshold = st.slider(
        "Threshold X (minutes)", 10, 40, 26, 1,
        help="A direct corridor exists between two kitchens only if the drive "
             "is under X minutes.")

    G = build_graph(times, threshold)
    ok, comps = connectivity(G)

    st.metric("Routes surviving", f"{G.number_of_edges()} of 21")
    if ok:
        st.success("Network is connected")
    else:
        st.error(f"Split into {len(comps)} parts")
        for c in comps:
            st.caption(" - " + ", ".join(c))

    with st.expander("Rejected by the threshold"):
        st.dataframe(rejected_by_threshold(times, threshold),
                     use_container_width=True, hide_index=True)

    st.divider()
    st.caption("21 real Google Maps drive times, one time of day for all pairs. "
               "No distance in this app is invented.")

t1, t2, t3, t4 = st.tabs(["Tab 1 - Network", "Tab 2 - Coverage",
                          "Tab 3 - Investment", "Tab 4 - Our working"])
with t1:
    tab1_network.render(G, threshold)
with t2:
    tab2_coverage.render(G, threshold)
with t3:
    tab3_investment.render()
with t4:
    tab4_working.render(threshold)
