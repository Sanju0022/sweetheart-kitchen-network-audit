"""Shared data layer. Owned by the Data Lead.

Loads the real Google Maps drive times, applies the threshold X, and builds
the graph every tab works from. Nothing here is hard-coded except the branch
coordinates, which are the Google Maps pin locations.
"""
import pandas as pd
import networkx as nx
import streamlit as st

# Google Maps pin coordinates for the seven Sweetheart Kitchen branches.
COORDS = {
    "Business Bay": (25.1845, 55.2721),
    "Al Warqa":     (25.1633, 55.4190),
    "Deira":        (25.2640, 55.3317),
    "Sharjah":      (25.3463, 55.4209),
    "Dubai Marina": (25.0782, 55.1401),
    "DSO":          (25.1278, 55.3813),
    "Al Barsha":    (25.1124, 55.2062),
}

TIMES_CSV = "sweetheart_times.csv"


@st.cache_data
def load_times():
    """All 21 pairs, as collected from Google Maps (Tuesday 10am)."""
    return pd.read_csv(TIMES_CSV)


def build_graph(times_df, threshold):
    """Keep only routes strictly under the threshold, then build the graph.

    Every branch is added as a node first, so a branch cut off by a low
    threshold still shows up -- that is the connectivity finding, not a crash.
    """
    G = nx.Graph()
    G.add_nodes_from(COORDS.keys())
    for _, r in times_df.iterrows():
        if int(r["Minutes"]) < threshold:
            G.add_edge(r["From"], r["To"], weight=int(r["Minutes"]))
    return G


def rejected_by_threshold(times_df, threshold):
    """The pairs the threshold removed. Needed to justify X in the viva."""
    return times_df[times_df["Minutes"] >= threshold].sort_values("Minutes")


def connectivity(G):
    """DFS connectivity check -- Step 2.2 of the brief."""
    connected = nx.is_connected(G) if G.number_of_nodes() else False
    components = [sorted(c) for c in nx.connected_components(G)]
    return connected, components
