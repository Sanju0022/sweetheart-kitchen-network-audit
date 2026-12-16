"""Tab 1 - The network.  OWNER: [Network Analyst name]

Minimum spanning tree via Kruskal, the toggle, the cost comparison, and the
list of routes Kruskal rejected with the reason.
"""
import networkx as nx
import plotly.graph_objects as go
import streamlit as st

from data_loader import COORDS

# Plotly renamed the map traces in v6 (Scattermapbox -> Scattermap). Support both
# so the app runs whatever version Streamlit Community Cloud installs.
_HAS_NEW_MAP = hasattr(go, "Scattermap")
_ScatterMap = go.Scattermap if _HAS_NEW_MAP else go.Scattermapbox


def _map_layout(center_lat, center_lon, zoom):
    cfg = dict(style="open-street-map", center=dict(lat=center_lat, lon=center_lon), zoom=zoom)
    return {"map": cfg} if _HAS_NEW_MAP else {"mapbox": cfg}


def kruskal_trace(G):
    """Re-run Kruskal by hand so we can report WHY each route was rejected.

    networkx would give us the tree directly, but the brief wants the
    rejections explained, and that means walking the sorted edge list
    ourselves with a union-find.
    """
    parent = {n: n for n in G.nodes()}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    taken, rejected = [], []
    edges = sorted(G.edges(data=True), key=lambda e: e[2]["weight"])
    for u, v, d in edges:
        ru, rv = find(u), find(v)
        if ru == rv:
            rejected.append((u, v, d["weight"]))   # would close a loop
        else:
            parent[ru] = rv
            taken.append((u, v, d["weight"]))
    return taken, rejected


def network_map(G, highlight_edges, title):
    """Real map with the branches as pins and the routes drawn between them."""
    fig = go.Figure()
    hl = {frozenset((u, v)) for u, v, _ in highlight_edges}

    for u, v, d in G.edges(data=True):
        on = frozenset((u, v)) in hl
        fig.add_trace(_ScatterMap(
            lat=[COORDS[u][0], COORDS[v][0]],
            lon=[COORDS[u][1], COORDS[v][1]],
            mode="lines",
            line=dict(width=4 if on else 1.5, color="#2563eb" if on else "#cbd5e1"),
            hoverinfo="text",
            text=f"{u} - {v}: {d['weight']} min",
            showlegend=False,
        ))

    fig.add_trace(_ScatterMap(
        lat=[c[0] for c in COORDS.values()],
        lon=[c[1] for c in COORDS.values()],
        mode="markers+text",
        marker=dict(size=12, color="#dc2626"),
        text=list(COORDS.keys()),
        textposition="top right",
        textfont=dict(size=11),
        hoverinfo="text",
        showlegend=False,
    ))

    lats = [c[0] for c in COORDS.values()]
    lons = [c[1] for c in COORDS.values()]
    fig.update_layout(
        **_map_layout(sum(lats) / len(lats), sum(lons) / len(lons), 9.3),
        margin=dict(l=0, r=0, t=30, b=0), height=460, title=title,
    )
    return fig


def render(G, threshold):
    st.header("Tab 1 - The network")
    st.caption("Owner: [Network Analyst name]")

    if G.number_of_edges() == 0:
        st.error(f"No routes survive at X = {threshold} minutes. Raise the threshold.")
        return

    taken, rejected = kruskal_trace(G)

    total_all = sum(d["weight"] for _, _, d in G.edges(data=True))
    total_mst = sum(w for _, _, w in taken)
    saving = (total_all - total_mst) / total_all * 100 if total_all else 0

    show_mst = st.toggle("Show the minimum network only", value=True)

    c1, c2, c3 = st.columns(3)
    c1.metric("All surviving routes", f"{G.number_of_edges()} routes", f"{total_all} min total")
    c2.metric("Minimum network", f"{len(taken)} routes", f"{total_mst} min total")
    c3.metric("Drive time saved", f"{saving:.1f}%", f"{total_all - total_mst} min less")

    st.plotly_chart(
        network_map(G, taken if show_mst else list(G.edges(data="weight")),
                    "Minimum network" if show_mst else "All surviving routes"),
        use_container_width=True,
    )

    st.info(
        f"**Why {len(taken)} routes?** A minimum spanning tree over "
        f"{G.number_of_nodes()} branches always has exactly {G.number_of_nodes()} - 1 = "
        f"{G.number_of_nodes() - 1} routes. Any fewer and some branch is cut off; "
        f"any more and you have paid for a loop."
    )

    st.subheader("Routes Kruskal kept")
    st.dataframe({"Route": [f"{u} - {v}" for u, v, _ in taken],
                  "Minutes": [w for _, _, w in taken]},
                 use_container_width=True, hide_index=True)

    st.subheader("Routes Kruskal rejected, and why")
    st.caption("Taken in ascending order of drive time; each of these would have closed a loop.")
    st.dataframe({"Route": [f"{u} - {v}" for u, v, _ in rejected],
                  "Minutes": [w for _, _, w in rejected],
                  "Reason": ["Would form a loop" for _ in rejected]},
                 use_container_width=True, hide_index=True)
