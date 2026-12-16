# Sweetheart Kitchen — The Network Audit

Which of seven cloud kitchens across Dubai and Sharjah should hold shared inventory, so
no outlet runs out during peak hours? A four-tab Streamlit audit of the delivery-time
network: connectivity, shortest-path service coverage, an investment choice under budget,
and the hand-trace working shown step by step.

MAIB — Design and Analysis of Algorithms, final project (group project).

## The network

Seven branches: Business Bay (hub), Deira, Al Barsha, Dubai Marina, Dubai Silicon Oasis,
Al Warqa, Sharjah. Edges are inter-branch drive times; corridors above a threshold X are
rejected before the graph is built.

## What the audit found

| Question | Answer |
|---|---|
| Best hub by average drive time | **Business Bay** — 26.7 min average to the other six |
| Corridors surviving the threshold (X = 31 min) | 13 |
| Branches meeting the 20-minute service promise from the hub | 2 of 6 |
| Slowest branch | Sharjah, 45 min, reached via Deira — not directly |
| Single point of failure | Deira is an articulation point: Sharjah is reachable only through it |

Hub comparison, average minutes to the other six: Business Bay 26.7, Deira 29.2,
Al Warqa 32.5, Al Barsha 33.3, DSO 34.2, Dubai Marina 43.3, Sharjah 45.8. Moving the hub
to Dubai Marina or Sharjah would leave four branches reachable only via another kitchen.

## Algorithms

- **Connectivity / articulation points** — whether the network holds together, and which
  single branch breaks it
- **Dijkstra** — shortest path from each candidate hub, with every iteration and
  relaxation step exported (`Tab2_outputs/04`, `05`) so the dashboard can be checked
  against a hand-trace
- **Minimum spanning tree (Prim / Kruskal)** — the cheapest network that still connects
  every branch, compared against the fastest-route network (`Tab2_outputs/11`)
- **Knapsack** — which corridor upgrades to buy within a fixed budget (`upgrades.csv`)

Ties are settled in alphabetical order, the same rule the connectivity analysis uses.
Final times do not depend on the tie rule.

## Data caveat

The 21 inter-branch times are **estimated range maxima, not Google Maps verified**.
`real_vs_estimated_times.csv` and `google_maps_times_for_data_sheet.csv` hold the
comparison and the sheet to fill. Regenerate the `Tab2_outputs/` files once verified
times are in place — every figure above moves with them.

## Layout

```
streamlit_app/       the submitted app: app.py + tab1_network, tab2_coverage,
                     tab3_investment, tab4_working, data_loader
tab*.py, app.py      the same tabs at the repo root (integration copy)
Tab2_outputs/        12 exported CSVs: graph, adjacency matrix, Dijkstra iterations
                     and relaxation steps, per-hub distances, coverage, MST comparison
*.html               generated offline dashboards (network audit, service coverage,
                     and the merged audit)
Tab2_Dijkstra_Routing_Analyst.ipynb   the routing analysis notebook
```

## Run it

```bash
cd streamlit_app
pip install -r requirements.txt
streamlit run app.py
```

The HTML dashboards are offline single files — just open them.

## Notes

The instructor's project brief, the blank worksheets and the self-check answer keys are
deliberately not included.
