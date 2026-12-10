# Campus Delivery Route Planner

**Team Members:** Xavier Huang, Bruce Wilson, Dean Duffield

A Python route-planning project that computes low-distance delivery schedules for a single campus courier across **18 buildings** and **32 two-way walkways**. The courier starts and ends at **Poplar Mail Center (`B16`)**, completes up to **30 pickup-and-dropoff requests**, and carries at most **15.0 kg** at any one time.

---

## Project Structure

The codebase is organized into five modular Python files with a one-way dependency chain (`graph_manager.py` + `delivery_state.py` → `solvers.py` → `delivery_scaffold.py` → `evaluate.py`):

| File | Description |
| :--- | :--- |
| `graph_manager.py` | Implements `CampusGraph`, storing walkways in a nested adjacency dictionary and precomputing all-pairs shortest paths via binary-heap Dijkstra for $O(1)$ distance lookups (`get_distance`) and path reconstruction (`get_path`). |
| `delivery_state.py` | Implements `DeliveryState`, tracking the courier's current building, `unpicked` and `carried` package sets, active load weight, lightweight `clone()` copies, and deterministic `get_legal_actions()` under the 15.0 kg capacity limit. |
| `solvers.py` | Implements all three routing strategies (`existing_greedy_batch`, `dijkstra_nearest`, `dijkstra_lookahead`), upfront capacity validation (`_validate_capacity`), and `SOLVER_REGISTRY`. |
| `delivery_scaffold.py` | Main entry point containing `load_data()` (with automatic CSV path resolution), the unmodified `check_solution()` and `print_report()` grading utilities, and `solve()`. |
| `evaluate.py` | Benchmarks every solver in `SOLVER_REGISTRY` across `SMALL` ($N=8$), `MEDIUM` ($N=16$), and `FULL` ($N=30$), validates every plan with `check_solution()`, and runs the `SMALL` $8!$ sequential brute-force baseline. |

### Data Files
* `buildings.csv` — Campus building IDs and metadata (18 buildings).
* `pathways.csv` — Undirected campus walkways with walking distances in meters (32 edges).
* `deliveries.csv` — Delivery requests with `request_id`, `pickup`, `dropoff`, `size_kg`, and `priority` (30 requests).

*(Note: `load_data()` automatically locates the CSV files whether they are in the same directory as the scripts, in a subfolder such as `data/`, or one directory up.)*

---

## Requirements

* **Python 3.8+**
* **No external dependencies** — uses only the Python standard library (`csv`, `heapq`, `itertools`, `pathlib`, `time`).

---

## How to Run

Make sure all five `.py` files are in the same folder and the three `.csv` files are in that folder (or a subfolder), then run either command from your terminal:

### 1. Run the Default Solver (`dijkstra_lookahead`)
Validates the default solver on `SMALL`, `MEDIUM`, and `FULL` and prints each `check_solution()` report along with the stop-by-stop delivery plan:

```bash
python3 delivery_scaffold.py
```

### 2. Run the Full Benchmark & Brute-Force Comparison
Compares all three solvers across `SMALL`, `MEDIUM`, and `FULL` (validity, total distance, and runtime) and computes the `SMALL` $8!$ sequential brute-force baseline:

```bash
python3 evaluate.py
```

### 3. Programmatic Usage
You can also call `solve()` directly from another script and choose any registered solver via the `method` parameter:

```python
import delivery_scaffold as ds

buildings, pathways, deliveries = ds.load_data()

# Default solver ("dijkstra_lookahead")
plan = ds.solve(buildings, pathways, deliveries)

# Switch solver strategy: "existing_greedy_batch", "dijkstra_nearest", or "dijkstra_lookahead"
plan_fast = ds.solve(buildings, pathways, deliveries, method="dijkstra_nearest")

result = ds.check_solution(buildings, pathways, deliveries, plan)
ds.print_report(result, label="FULL (n=30)")
```

---

## Available Solvers

1. **`existing_greedy_batch` (Baseline):** Sorts requests by priority (`HIGH` → `NORMAL` → `LOW`) and packs them into 15.0 kg batches without considering building distances.
2. **`dijkstra_nearest` (Fast Greedy):** At each step, moves to the closest legal stop using precomputed Dijkstra distances, breaking ties by dropoffs before pickups, then priority, then `request_id`.
3. **`dijkstra_lookahead` (Default):** Connectivity-aware 1-step lookahead rollout. At each step, simulates taking every legal move and finishing the remaining route with `dijkstra_nearest`, then commits to the move with the lowest projected total distance.

---

## Verified Benchmark Results

All plans pass `check_solution()` (`valid=True`) with 100% of requests delivered:

| Dataset | Solver | Valid | Total Distance | Runtime | vs. Baseline |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **`SMALL` ($N=8$)** | `existing_greedy_batch` | `True` | `5,567.0 m` | `0.027 ms` | — |
| **`SMALL` ($N=8$)** | `dijkstra_nearest` | `True` | `3,182.0 m` | `0.100 ms` | `-42.8%` |
| **`SMALL` ($N=8$)** | **`dijkstra_lookahead`** | **`True`** | **`2,670.0 m`** | **`1.462 ms`** | **`-52.0%`** |
| **`MEDIUM` ($N=16$)** | `existing_greedy_batch` | `True` | `11,688.0 m` | `0.023 ms` | — |
| **`MEDIUM` ($N=16$)** | `dijkstra_nearest` | `True` | `7,035.0 m` | `0.137 ms` | `-39.8%` |
| **`MEDIUM` ($N=16$)** | **`dijkstra_lookahead`** | **`True`** | **`6,251.0 m`** | **`9.757 ms`** | **`-46.5%`** |
| **`FULL` ($N=30$)** | `existing_greedy_batch` | `True` | `22,183.0 m` | `0.039 ms` | — |
| **`FULL` ($N=30$)** | `dijkstra_nearest` | `True` | `13,551.0 m` | `0.314 ms` | `-38.9%` |
| **`FULL` ($N=30$)** | **`dijkstra_lookahead`** | **`True`** | **`11,917.0 m`** | **`76.924 ms`** | **`-46.3%`** |

* **`SMALL` $8!$ Sequential Brute-Force Baseline:** `3,935.0 m` (`63.68 ms`). Both Dijkstra solvers beat the optimal one-at-a-time ordering (`dijkstra_lookahead` by `32.1%`) by interleaving pickups and dropoffs within the `15.0 kg` carrying capacity.