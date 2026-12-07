import itertools
import time
import delivery_scaffold as ds
from graph_manager import CampusGraph
from solvers import SOLVER_REGISTRY

def run_small_sequential_bruteforce(graph, small_deliveries, depot="B16"):
    """Exact 8! baseline on SMALL."""
    # Tries all 8! = 40,320 orderings of the first 8 requests, delivering ONE
    # package at a time (pick up, deliver, then the next one).

    # NOTE: this is the best ONE-AT-A-TIME plan, not the true optimum.
    # Our solvers carry several packages at once, so they can beat it
    best_dist = float("inf")
    best_order = None

    for perm in itertools.permutations(small_deliveries):
        cur = depot
        total = 0.0
        for req in perm:
            total += graph.get_distance(cur, req["pickup"])
            total += graph.get_distance(req["pickup"], req["dropoff"])
            cur = req["dropoff"]
        total += graph.get_distance(cur, depot)

        if total < best_dist:
            best_dist = total
            best_order = [r["request_id"] for r in perm]

    return best_dist, best_order


def main():
    # Builds the graph once, then runs every solver on SMALL/MEDIUM/FULL,
    # validating each plan with check_solution() and timing it.
    # Finishes with the brute-force comparison on SMALL.
    buildings, pathways, deliveries = ds.load_data()
    graph = CampusGraph(buildings, pathways)
    for label, n in [("SMALL", 8), ("MEDIUM", 16), ("FULL", 30)]:
        subset = deliveries[:n]
        print(f"\n================ {label} (N={n}) ================")
        for name in SOLVER_REGISTRY:
            t0 = time.perf_counter()
            plan = ds.solve(buildings, pathways, subset, method=name, graph=graph)
            elapsed_ms = (time.perf_counter() - t0) * 1000
            result = ds.check_solution(buildings, pathways, subset, plan)

            print(
                f"{name:22s} | valid={str(result['valid']):5s} "
                f"| dist={result['total_distance_m']:8.1f} m "
                f"| time={elapsed_ms:8.3f} ms"
            )
            if not result["valid"]:
                ds.print_report(result, label=f"{label} - {name}")

    t0 = time.perf_counter()
    bf_dist, bf_order = run_small_sequential_bruteforce(graph, deliveries[:8])
    bf_ms = (time.perf_counter() - t0) * 1000
    print(f"\nSMALL 8! Sequential Brute-Force: {bf_dist:.1f} m ({bf_ms:.2f} ms)")
    print(f"Best sequential order: {bf_order}")


if __name__ == "__main__":
    main()