"""Tab 2 - Service coverage.  OWNER: Sanjay Seemakurti

Dijkstra from any chosen hub, with the service promise as a slider.
Everything on this tab recomputes when the hub, the promise, the threshold
or the set of open kitchens changes. Nothing is stored or hard-coded.

Ties: equal tentative times are settled in alphabetical order (the same rule
as the Data Lead's DFS and the HTML dashboard).
"""
import networkx as nx
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from data_loader import ALPHA, COORDS, kruskal

# Plotly renamed its map traces in v6; support both versions.
_HAS_NEW_MAP = hasattr(go, "Scattermap")
_ScatterMap = go.Scattermap if _HAS_NEW_MAP else go.Scattermapbox

INF = float("inf")
BRANCHES = list(ALPHA)          # alphabetical: decides ties and the table columns


def dijkstra_with_log(G, source):
    """Dijkstra written out in full. Each log row records the tentative times
    at the moment a branch is settled, so it can be compared with the
    hand-trace row by row."""
    dist = {b: INF for b in BRANCHES}
    prev = {b: None for b in BRANCHES}
    dist[source] = 0
    settled, log = set(), []
    while len(settled) < len(BRANCHES):
        cand = {b: d for b, d in dist.items() if b not in settled and d < INF}
        if not cand:
            break                                   # the rest are unreachable
        cur = min(cand, key=cand.get)               # smallest tentative time; ties -> alphabetical
        log.append((cur, dict(dist)))
        settled.add(cur)
        for nb in G.neighbors(cur):                 # relax its neighbours
            w = G[cur][nb]["weight"]
            if nb not in settled and dist[cur] + w < dist[nb]:
                dist[nb] = dist[cur] + w
                prev[nb] = cur
    return dist, prev, log


def path_to(prev, source, target):
    """Walk the previous-branch map backwards to rebuild the route."""
    route, node = [], target
    while node is not None:
        route.append(node)
        node = prev[node]
    route.reverse()
    return route if route and route[0] == source else []


def close_kitchens(G, closed):
    """What-if: a closed kitchen keeps its pin but loses every corridor."""
    H = G.copy()
    H.remove_edges_from(list(H.edges(closed)))
    return H


def coverage_map(H, hub, prev, dist, promise, closed, focus):
    fig = go.Figure()
    tree = set()
    for b in BRANCHES:
        p = path_to(prev, hub, b)
        tree |= {frozenset(e) for e in zip(p, p[1:])}
    focus_edges = set()
    if focus:
        p = path_to(prev, hub, focus)
        focus_edges = {frozenset(e) for e in zip(p, p[1:])}

    for u, v, d in H.edges(data=True):
        k = frozenset((u, v))
        on, foc = k in tree, k in focus_edges
        fig.add_trace(_ScatterMap(
            lat=[COORDS[u][0], COORDS[v][0]], lon=[COORDS[u][1], COORDS[v][1]],
            mode="lines", hoverinfo="text", text=f"{u} - {v}: {d['weight']} min",
            line=dict(width=7 if foc else (4 if on else 1.5),
                      color="#c25e00" if foc else ("#0b5fa5" if on else "#c9d3dc")),
            showlegend=False))

    colours, labels = [], []
    for b in BRANCHES:
        if b == hub:
            colours.append("#c25e00"); labels.append(f"{b} (hub)")
        elif b in closed:
            colours.append("#9aa5b1"); labels.append(f"{b} (closed)")
        elif dist[b] == INF:
            colours.append("#9aa5b1"); labels.append(f"{b} (unreachable)")
        else:
            colours.append("#1d7a4c" if dist[b] <= promise else "#b3341f")
            labels.append(f"{b} {int(dist[b])} min")
    fig.add_trace(_ScatterMap(
        lat=[COORDS[b][0] for b in BRANCHES], lon=[COORDS[b][1] for b in BRANCHES],
        mode="markers+text", marker=dict(size=13, color=colours),
        text=labels, textposition="top right", textfont=dict(size=11),
        hoverinfo="text", showlegend=False))

    lats = [c[0] for c in COORDS.values()]
    lons = [c[1] for c in COORDS.values()]
    cfg = dict(style="open-street-map",
               center=dict(lat=sum(lats) / len(lats), lon=sum(lons) / len(lons)), zoom=9.3)
    fig.update_layout(**({"map": cfg} if _HAS_NEW_MAP else {"mapbox": cfg}),
                      margin=dict(l=0, r=0, t=0, b=0), height=440)
    return fig


def render(G, times, threshold):
    st.header("Tab 2 - Service coverage")
    st.caption("Owner: Sanjay Seemakurti")

    # ---- controls -------------------------------------------------------
    # Fixed option lists, so changing one control never resets another.
    c1, c2 = st.columns([2, 3])
    hub = c1.selectbox("Hub branch", BRANCHES, index=BRANCHES.index("Business Bay"))
    promise = c2.slider("Service promise (minutes)", 5, 60, 20, 1)
    c2.caption("Pass means the van arrives at or within the promise "
               "(a branch exactly on the promise passes). Ties in Dijkstra are settled "
               "in alphabetical order; the final times do not depend on it.")
    picked = st.multiselect(
        "Close a kitchen (what-if)", BRANCHES, default=[],
        help="A closed kitchen loses all its corridors. Use it to test what "
             "happens to coverage if a branch shuts.")
    closed = [b for b in picked if b != hub]
    if hub in picked:
        st.caption(f"{hub} is the hub, so it stays open.")
    open_branches = [b for b in BRANCHES if b not in closed]

    H = close_kitchens(G, closed)
    dist, prev, log = dijkstra_with_log(H, hub)

    others = [b for b in open_branches if b != hub]
    reach = [b for b in others if dist[b] < INF]
    passes = [b for b in reach if dist[b] <= promise]
    fails = [b for b in reach if dist[b] > promise]
    gone = [b for b in others if dist[b] == INF]

    # ---- summary --------------------------------------------------------
    m1, m2, m3, m4 = st.columns(4)
    m1.metric(f"Within {promise} min", f"{len(passes)} of {len(others)}")
    m2.metric("Miss the promise", f"{len(fails) + len(gone)} of {len(others)}")
    m3.metric("Mean time from hub",
              f"{sum(dist[b] for b in reach) / len(reach):.1f} min" if reach else "-")
    m4.metric("Kitchens closed", str(len(closed)))

    # single point of failure, relative to the chosen hub
    spof = []
    for a in others:
        H2 = close_kitchens(H, [a])
        d2, _, _ = dijkstra_with_log(H2, hub)
        lost = [b for b in reach if b != a and d2[b] == INF]
        if lost:
            spof.append((a, lost))
    if spof:
        st.error("**Single point of failure:** " + " | ".join(
            f"if **{a}** closes, {', '.join(lost)} lose{'s' if len(lost) == 1 else ''} "
            f"every route from {hub}" for a, lost in spof))
    elif not gone:
        st.success(f"No single point of failure: any one kitchen can close and "
                   f"{hub} still reaches the rest.")

    # ---- table and map --------------------------------------------------
    rows = [{"Branch": hub, "Minutes": 0, "Fastest route": "hub", "Via": "-", "Status": "HUB"}]
    for b in sorted(BRANCHES, key=lambda z: (z in closed, dist[z])):
        if b == hub:
            continue
        if b in closed:
            rows.append({"Branch": b, "Minutes": None, "Fastest route": "closed",
                         "Via": "-", "Status": "CLOSED"})
        elif dist[b] == INF:
            rows.append({"Branch": b, "Minutes": None, "Fastest route": "no route at this threshold",
                         "Via": "-", "Status": "UNREACHABLE"})
        else:
            p = path_to(prev, hub, b)
            rows.append({"Branch": b, "Minutes": int(dist[b]),
                         "Fastest route": "  ->  ".join(p),
                         "Via": "direct" if len(p) == 2 else f"{len(p) - 1} legs",
                         "Status": "PASS" if dist[b] <= promise else "FAIL"})

    left, right = st.columns([1, 1])
    with left:
        st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
        focus_choice = st.selectbox("Highlight the route to", ["(none)"] + reach)
        focus = None if focus_choice == "(none)" else focus_choice
        if focus:
            p = path_to(prev, hub, focus)
            st.caption(f"{' -> '.join(p)} = {int(dist[focus])} min, "
                       f"{'PASS' if dist[focus] <= promise else 'FAIL'} at {promise} min.")
    with right:
        st.plotly_chart(coverage_map(H, hub, prev, dist, promise, closed, focus),
                        width="stretch")

    st.markdown("**Every route, in words**")
    order = sorted(reach, key=lambda z: dist[z])
    st.markdown("\n".join(
        f"{i}. {' → '.join(path_to(prev, hub, b))}, **{int(dist[b])} minutes** "
        f"{':green[PASS]' if dist[b] <= promise else ':red[FAIL]'}"
        for i, b in enumerate(order, 1)) + "".join(f"\n- {b}: no route from {hub} at X = {threshold}" for b in gone))

    multi = [b for b in reach if len(path_to(prev, hub, b)) > 2]
    if reach and not multi and not closed:
        hint = (f"Every kitchen is reached directly, because {hub} has a corridor of its own to "
                f"every kitchen at X = {threshold}, so no detour is ever faster.")
        for x in range(threshold - 1, 4, -1):          # the first lower X that forces a detour
            Gx = nx.Graph()
            Gx.add_nodes_from(BRANCHES)
            Gx.add_weighted_edges_from([(u, v, d["weight"]) for u, v, d in G.edges(data=True) if d["weight"] < x])
            if not nx.is_connected(Gx):
                break
            dx, px, _ = dijkstra_with_log(Gx, hub)
            mb = next((b for b in BRANCHES if b != hub and len(path_to(px, hub, b)) > 2), None)
            if mb:
                hint += (f" Lower X to **{x}** and the direct {hub} - {mb} road ({G[hub][mb]['weight']} min) "
                         f"stops being a corridor, so the van goes **{' → '.join(path_to(px, hub, mb))}, "
                         f"{int(dx[mb])} minutes**.")
                break
        st.info(hint)
    elif multi:
        st.caption(f"{len(multi)} of {len(others)} kitchens are reached through another kitchen rather than directly.")

    if fails or gone:
        st.warning(f"**Fails the {promise}-minute promise from {hub}:** "
                   f"{', '.join(fails + gone)}. These are the branches Tab 3 can spend money on.")
    else:
        st.success(f"Every open branch is within {promise} minutes of {hub}. "
                   "Tighten the promise, or Tab 3 has nothing to fund.")

    # ---- Dijkstra step by step -----------------------------------------
    with st.expander("Dijkstra, step by step - compare with the hand-trace", expanded=True):
        st.caption("Each row shows the tentative time to every branch at the moment the "
                   "branch in the last column is settled. 'inf' means not reached yet.")
        steps = []
        for i, (cur, snap) in enumerate(log, start=1):
            r = {"Iter": i}
            for b in BRANCHES:
                r[b] = "closed" if b in closed else ("inf" if snap[b] == INF else str(int(snap[b])))
            r["Settled"] = cur
            steps.append(r)
        st.dataframe(pd.DataFrame(steps), width="stretch", hide_index=True)

    # ---- hub comparison -------------------------------------------------
    st.subheader("Which hub would be the best choice?")
    st.caption(f"Every open kitchen tried as the hub, at X = {threshold} and a "
               f"{promise}-minute promise. Lowest mean is the strongest hub.")
    comp = []
    for cand in open_branches:
        d, p, _ = dijkstra_with_log(H, cand)
        oth = [b for b in open_branches if b != cand]
        rch = [b for b in oth if d[b] < INF]
        comp.append({
            "Hub": cand + ("  (current)" if cand == hub else ""),
            "Mean minutes": round(sum(d[b] for b in rch) / len(rch), 1) if rch else None,
            "Slowest branch (min)": int(max(d[b] for b in rch)) if rch else None,
            f"Pass at {promise} min": f"{sum(1 for b in rch if d[b] <= promise)} of {len(oth)}",
            "Reached via another kitchen": sum(1 for b in rch if len(path_to(p, cand, b)) > 2),
            "Cut off": len(oth) - len(rch),
        })
    comp.sort(key=lambda r: (r["Cut off"], r["Mean minutes"] if r["Mean minutes"] is not None else INF))
    st.dataframe(pd.DataFrame(comp), width="stretch", hide_index=True)

    # ---- viva answer ----------------------------------------------------
    with st.expander("Why doesn't the minimum network from Tab 1 also give the fastest delivery route?"):
        st.caption("Tab 1 builds the cheapest set of corridors. This compares travelling "
                   "along that minimum network against the direct corridor.")
        sub = H.subgraph([b for b in open_branches]).copy()
        open_times = times[~times["From"].isin(closed) & ~times["To"].isin(closed)]
        mst = nx.Graph()
        mst.add_nodes_from(open_branches)
        mst.add_weighted_edges_from(kruskal(open_times, threshold)[0])   # Tab 1's minimum network
        md, mp, _ = dijkstra_with_log(mst, hub)
        ks = [b for b in reach]
        slower = sorted([b for b in ks if md[b] > dist[b]], key=lambda b: -(md[b] - dist[b]))
        new_fail = [b for b in ks if dist[b] <= promise < md[b]]
        total_mst = int(sum(d["weight"] for _, _, d in mst.edges(data=True)))
        ans = ("**The short answer:** Kruskal and Dijkstra solve different problems. Kruskal finds the "
               "cheapest set of corridors that still connects every kitchen; it minimises the *total* "
               f"minutes of the whole network ({total_mst} min) and never asks how long any one trip takes. "
               "Dijkstra finds the fastest trip from one hub to each kitchen, and it may use corridors "
               "Kruskal threw away. ")
        if slower:
            w = slower[0]
            ans += (f"From **{hub}**, delivering only on the minimum network would make **{len(slower)} of "
                    f"{len(ks)}** kitchens slower; the worst is **{w}**: {int(dist[w])} minutes by the fastest "
                    f"route, {int(md[w])} on the minimum network.")
            if new_fail:
                ans += f" At a {promise}-minute promise, {', '.join(new_fail)} would go from PASS to FAIL."
        else:
            ans += f"From {hub} the minimum network happens to contain every fastest route; another hub will differ."
        st.markdown(ans)
        st.dataframe(pd.DataFrame([{
            "Kitchen": b, "Fastest (Dijkstra)": int(dist[b]),
            "Minimum network only": None if md[b] == INF else int(md[b]),
            "Extra": None if md[b] == INF else int(md[b] - dist[b]),
            "Route on the minimum network": " → ".join(path_to(mp, hub, b))} for b in ks]),
            width="stretch", hide_index=True)
        st.markdown("**Every pair that is slower on the minimum network**")
        rows2 = []
        for u, v, dd in sub.edges(data=True):
            try:
                via = nx.dijkstra_path_length(mst, u, v)
            except nx.NetworkXNoPath:
                continue
            if via > dd["weight"]:
                rows2.append({"Pair": f"{u} - {v}", "Direct (min)": dd["weight"],
                              "Along minimum network (min)": via,
                              "Extra": via - dd["weight"],
                              "Path forced by the minimum network":
                                  "  ->  ".join(nx.dijkstra_path(mst, u, v))})
        if rows2:
            rows2.sort(key=lambda r: -r["Extra"])
            w = rows2[0]
            st.warning(f"Worst case: **{w['Pair']}** is {w['Direct (min)']} minutes direct, "
                       f"but **{w['Along minimum network (min)']} minutes** along the minimum "
                       f"network. Kruskal minimises total corridors built, not travel time "
                       f"between any one pair.")
            st.dataframe(pd.DataFrame(rows2), width="stretch", hide_index=True)
        else:
            st.write("At this threshold the minimum network matches the direct route everywhere.")

    return hub, promise
