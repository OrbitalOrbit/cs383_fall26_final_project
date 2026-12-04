class DeliveryState:
    """Tracks agent location, carried load, and legal next actions."""

    def __init__(self, requests_by_id, depot="B16", capacity=15.0):
        self.requests = requests_by_id
        self.depot = depot
        self.capacity = capacity
        self.current_building = depot
        self.unpicked = set(requests_by_id.keys())
        self.carried = set()
        self.current_weight = 0.0

    def is_complete(self):
        return not self.unpicked and not self.carried

    def clone(self):
        """Lightweight state copy used by lookahead rollouts."""
        copy = DeliveryState.__new__(DeliveryState)
        copy.requests = self.requests
        copy.depot = self.depot
        copy.capacity = self.capacity
        copy.current_building = self.current_building
        copy.unpicked = set(self.unpicked)
        copy.carried = set(self.carried)
        copy.current_weight = self.current_weight
        return copy

    def get_legal_actions(self):
        """Return all valid (action, request_id, target_building) moves deterministically."""
        actions = []
        for rid in sorted(self.carried):
            actions.append(("dropoff", rid, self.requests[rid]["dropoff"]))
        for rid in sorted(self.unpicked):
            req = self.requests[rid]
            if self.current_weight + req["size_kg"] <= self.capacity + 1e-9:
                actions.append(("pickup", rid, req["pickup"]))
        return actions

    def apply_action(self, action, request_id, target_building):
        """Update carried set, active weight, and current building."""
        weight = self.requests[request_id]["size_kg"]
        if action == "pickup":
            self.unpicked.remove(request_id)
            self.carried.add(request_id)
            self.current_weight += weight
        elif action == "dropoff":
            self.carried.remove(request_id)
            self.current_weight -= weight
        else:
            raise ValueError(f"Unknown action: {action}")
        self.current_building = target_building