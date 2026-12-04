from delivery_state import DeliveryState

PRIORITY_RANK = {"HIGH": 0, "NORMAL": 1, "LOW": 2}
# Original priority based capacity code by Bruce.
"""
def Greedy_batch(deliveries, capacity, batches):
    # Sort requests so higher priorities are considered first; request_id
    # provides a consistent order when priorities tie.
    priority_rank = {"HIGH": 0, "NORMAL": 1, "LOW": 2}
    ordered = sorted(
        deliveries,
        key=lambda delivery: (
            priority_rank[delivery["priority"]],
            delivery["request_id"],
        ),
    )

    # Greedily fill each load up to capacity. Requests that do not fit
    # are deferred and considered for the next load.
    #batches = []
    pending = ordered
    while pending:
        batch = []
        deferred = []
        load_kg = 0.0

        for delivery in pending:
            weight = float(delivery["size_kg"])

            # A request heavier than the total capacity cannot be carried.
            if weight > capacity:
                raise ValueError(
                    f"Request {delivery['request_id']} exceeds capacity"
                )
            if load_kg + weight <= capacity + 1e-9:
                batch.append(delivery)
                load_kg += weight
            else:
                deferred.append(delivery)

        batches.append(batch)
        pending = deferred
"""

def greedy_batch(deliveries, capacity):
    """Modified original priority based capacity batching (kept for baseline comparison)."""
    ordered = sorted(
        deliveries,
        key=lambda delivery: (
            PRIORITY_RANK[delivery["priority"]],
            delivery["request_id"],
        ),
    )

    batches = []
    pending = ordered
    while pending:
        batch = []
        deferred = []
        load_kg = 0.0

        for delivery in pending:
            weight = float(delivery["size_kg"])
            if weight > capacity:
                raise ValueError(
                    f"Request {delivery['request_id']} exceeds capacity"
                )
            if load_kg + weight <= capacity + 1e-9:
                batch.append(delivery)
                load_kg += weight
            else:
                deferred.append(delivery)

        batches.append(batch)
        pending = deferred
    return batches


def solve_existing_greedy_batch(graph, deliveries, depot="B16", capacity=15.0):
    """Original distance-blind priority batching."""
    batches = greedy_batch(deliveries, capacity)
    plan = [{"building": depot, "action": "start"}]
    for batch in batches:
        for d in batch:
            plan.append({
                "building": d["pickup"],
                "action": "pickup",
                "request_id": d["request_id"],
            })
        for d in batch:
            plan.append({
                "building": d["dropoff"],
                "action": "dropoff",
                "request_id": d["request_id"],
            })
    plan.append({"building": depot, "action": "end"})
    return plan

def _select_nearest_action(graph, state):
    """Pick the closest legal next stop using Dijkstra distances."""
    legal = state.get_legal_actions()
    return min(
        legal,
        key=lambda move: (
            graph.get_distance(state.current_building, move[2]),
            0 if move[0] == "dropoff" else 1,
            PRIORITY_RANK[state.requests[move[1]]["priority"]],
            move[1],
        ),
    )


def solve_dijkstra_nearest(graph, deliveries, depot="B16", capacity=15.0):
    """Nearest-Legal-Stop Greedy over Dijkstra shortest paths."""
    requests_by_id = {d["request_id"]: d for d in deliveries}
    state = DeliveryState(requests_by_id, depot=depot, capacity=capacity)
    plan = [{"building": depot, "action": "start"}]

    while not state.is_complete():
        action, rid, target = _select_nearest_action(graph, state)
        state.apply_action(action, rid, target)
        plan.append({"building": target, "action": action, "request_id": rid})

    plan.append({"building": depot, "action": "end"})
    return plan


def _simulate_greedy_remaining(graph, sim_state):
    """Roll out nearest from a hypothetical state and return remaining distance."""
    dist_sum = 0.0
    while not sim_state.is_complete():
        action, rid, target = _select_nearest_action(graph, sim_state)
        dist_sum += graph.get_distance(sim_state.current_building, target)
        sim_state.apply_action(action, rid, target)
    dist_sum += graph.get_distance(sim_state.current_building, sim_state.depot)
    return dist_sum


def solve_dijkstra_lookahead(graph, deliveries, depot="B16", capacity=15.0):
    """Connectivity-Aware 1-Step Lookahead Rollout using Dijkstra."""
    requests_by_id = {d["request_id"]: d for d in deliveries}
    state = DeliveryState(requests_by_id, depot=depot, capacity=capacity)
    plan = [{"building": depot, "action": "start"}]

    while not state.is_complete():
        best_move = None
        best_projected_dist = float("inf")

        for action, rid, target in state.get_legal_actions():
            step_dist = graph.get_distance(state.current_building, target)
            sim_state = state.clone()
            sim_state.apply_action(action, rid, target)
            projected = step_dist + _simulate_greedy_remaining(graph, sim_state)

            if projected < best_projected_dist:
                best_projected_dist = projected
                best_move = (action, rid, target)

        action, rid, target = best_move
        state.apply_action(action, rid, target)
        plan.append({"building": target, "action": action, "request_id": rid})

    plan.append({"building": depot, "action": "end"})
    return plan


SOLVER_REGISTRY = {
    "existing_greedy_batch": solve_existing_greedy_batch,
    "dijkstra_nearest": solve_dijkstra_nearest,
    "dijkstra_lookahead": solve_dijkstra_lookahead,
}