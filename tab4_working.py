"""Tab 4 - Our working.  OWNER: [Integration Lead name]

Carries 10 group marks plus each analyst's 10 individual hand-trace marks.
Drop the four scans into a traces/ folder with these names and they appear.
"""
import os
import streamlit as st

TRACES = [
    ("connectivity", "Connectivity check (DFS)", "[Data Lead name]",
     "Walk from the hub, stack at each step, nodes marked visited in order, "
     "conclusion that all seven are reached."),
    ("kruskal", "Kruskal's table", "[Network Analyst name]",
     "All surviving routes sorted by minutes, each marked take or reject, "
     "with 'would form a loop' written against every rejection."),
    ("dijkstra", "Dijkstra table", "Sanjay Seemakurti",
     "One row per iteration: current node, tentative distances to all seven, "
     "which node is settled next."),
    ("knapsack", "Knapsack grid", "[Investment Analyst name]",
     "The DP grid, rows = upgrades, columns = budget in steps of 5, "
     "plus traceback arrows showing which upgrades were taken."),
]


def render(threshold):
    st.header("Tab 4 - Our working")
    st.caption("Owner: [Integration Lead name]")

    st.subheader("Our assumptions")
    st.markdown(f"""
| Assumption | Value | Why |
| --- | --- | --- |
| Threshold X | {threshold} minutes | [the team's reason -- write it in your own words] |
| Service promise | [X] minutes | [why this number, from the Dijkstra results] |
| Hub | [branch] | [why this branch] |
| Drive times | Google Maps, departing Tuesday 10am | Consistent time of day for all 21 pairs; treated as the same in both directions |
| Upgrade costs and benefits | See Tab 3 | Estimated by us; these are the only invented numbers in the project |
""")

    st.divider()
    st.subheader("The four hand-traces")
    st.caption("Each trace is written on paper by the person named on it, "
               "then checked against the dashboard on the same input.")

    for key, title, owner, what in TRACES:
        with st.expander(f"{title} - {owner}", expanded=False):
            img = next((p for p in (f"traces/{key}.jpg", f"traces/{key}.jpeg",
                                    f"traces/{key}.png") if os.path.exists(p)), None)
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("**Hand-trace**")
                if img:
                    st.image(img, use_container_width=True)
                else:
                    st.warning(f"Missing. Save the scan as traces/{key}.jpg")
                    st.caption(what)
            with c2:
                st.markdown("**Dashboard, same input**")
                shot = next((p for p in (f"traces/{key}_dashboard.jpg",
                                         f"traces/{key}_dashboard.png")
                             if os.path.exists(p)), None)
                if shot:
                    st.image(shot, use_container_width=True)
                else:
                    st.warning(f"Missing. Save as traces/{key}_dashboard.jpg")
            st.text_input("Do they agree?", key=f"agree_{key}",
                          placeholder="e.g. These agree - both give a minimum "
                                      "network of 6 routes totalling 94 minutes.")

    st.divider()
    st.subheader("Who did what")
    st.markdown("""
| Member | Role | Produced |
| --- | --- | --- |
| [Name] | Data Lead | The data file, the connectivity hand-trace |
| [Name] | Network Analyst | Tab 1, the Kruskal hand-trace |
| [Name] | Routing Analyst | Tab 2, the Dijkstra hand-trace |
| [Name] | Investment Analyst | Tab 3, the knapsack hand-trace |
| [Name] | Integration & Business Lead | The deployed app, this tab, the recommendation |
""")
