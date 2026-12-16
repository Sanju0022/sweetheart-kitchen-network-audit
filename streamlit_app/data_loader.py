"""Shared data layer. Owner: Mahi Chopra (Data Lead).

Loads the 21 Google Maps drive times, applies the threshold X and builds the
graph every tab works from. sweetheart_times.csv is the ONLY place the drive
times live: change them there and every tab follows.

Tie rules (the same as the HTML dashboard and the hand-traces):
  * Kruskal: equal times keep their row order in sweetheart_times.csv.
  * Dijkstra and DFS: equal times are settled in alphabetical order.
"""
import pandas as pd
import networkx as nx
import streamlit as st

DATA_NOTE = ("All 21 drive times are Google Maps driving times for a van leaving at "
             "10:00 on Tuesday 3 November 2026 (Dubai time), measured between each "
             "kitchen's Google Maps pin.")

# Google Maps pin of each Sweetheart Kitchen branch (checked one by one).
COORDS = {
    "Al Barsha":    (25.0801800, 55.2074700),   # Red Sea Building
    "Al Warqa":     (25.1912850, 55.4060196),   # Algeria St, Building 3
    "Business Bay": (25.1880433, 55.2701869),   # Marasi Drive (the hub)
    "Deira":        (25.2748865, 55.3284367),   # 1072 Building
    "DSO":          (25.1192129, 55.3956983),   # Souq Extra Mall, Dubai Silicon Oasis
    "Dubai Marina": (25.0774000, 55.1370000),   # the Data Lead's pin
    "Sharjah":      (25.3488028, 55.4093485),   # Oasis Mall, Al Ghubaiba
}
# Alphabetical, ignoring case -- the order Dijkstra and DFS use to settle ties.
ALPHA = sorted(COORDS, key=str.lower)

TIMES_CSV = "sweetheart_times.csv"


@st.cache_data
def load_times():
    """All 21 pairs, in the Data Lead file's row order."""
    return pd.read_csv(TIMES_CSV)


def corridors(times_df, threshold):
    """Pairs strictly under X, in file row order: (u, v, minutes, row)."""
    return [(r.From, r.To, int(r.Minutes), i)
            for i, r in enumerate(times_df.itertuples(index=False))
            if int(r.Minutes) < threshold]


def build_graph(times_df, threshold):
    """Every kitchen is a node (so a cut-off kitchen still shows); an edge is a corridor."""
    G = nx.Graph()
    G.add_nodes_from(ALPHA)
    for u, v, m, _ in corridors(times_df, threshold):
        G.add_edge(u, v, weight=m)
    return G


def kruskal(times_df, threshold):
    """Kruskal by hand with union-find. Shortest first; ties keep file row order.

    Returns (kept, rejected) as lists of (u, v, minutes).
    """
    parent = {n: n for n in ALPHA}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    kept, rejected = [], []
    for u, v, m, _ in sorted(corridors(times_df, threshold), key=lambda e: (e[2], e[3])):
        ru, rv = find(u), find(v)
        if ru == rv:
            rejected.append((u, v, m))      # both ends already joined: a loop
        else:
            parent[ru] = rv
            kept.append((u, v, m))
    return kept, rejected


def rejected_by_threshold(times_df, threshold):
    """The pairs the threshold removed. Needed to justify X in the viva."""
    return times_df[times_df["Minutes"] >= threshold].sort_values("Minutes", kind="stable")


def dfs_order(G, start):
    """Recursive DFS, neighbours alphabetical -- the Data Lead's hand-trace."""
    seen, order = set(), []

    def go(n):
        seen.add(n)
        order.append(n)
        for m in sorted(G.neighbors(n), key=str.lower):
            if m not in seen:
                go(m)
    go(start)
    return order


def connectivity(G, start="Business Bay"):
    """DFS connectivity check -- Step 2.2 of the brief."""
    order = dfs_order(G, start)
    components = [sorted(c, key=str.lower) for c in nx.connected_components(G)]
    return len(order) == G.number_of_nodes(), components
