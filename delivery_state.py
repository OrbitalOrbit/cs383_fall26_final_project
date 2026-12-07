class DeliveryState:
    """Tracks agent location, carried load, and legal next actions."""
    # Snapshot of the courier mid-route: current location, packages being
    # carried, packages not yet picked up, and current weight.
    # Solvers use this to know which moves are legal at each step.

    def __init__(self, requests_by_id, depot="B16", capacity=15.0):
        # Courier starts at the depot carrying nothing; every request is "unpicked".
        self.requests = requests_by_id
        self.depot = depot
        self.capacity = capacity
        self.current_building = depot
        self.unpicked = set(requests_by_id.keys())
        self.carried = set()
        self.current_weight = 0.0

    def is_complete(self):
        # Done when nothing is left to pick up AND nothing is still being carried.
        return not self.unpicked and not self.carried

    def clone(self):
        """Lightweight state copy used by lookahead rollouts."""
        # Fast copy for "what-if" simulations in the lookahead solver.
        # Copies the sets that change; shares the requests dict, which is
        # never modified, so it doesn't need copying.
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
        # Lists every valid next move as (action, request_id, building):
        #   - drop off anything currently carried (always legal)
        #   - pick up any unpicked request that still fits under capacity
        # Sorted by request_id so results are deterministic (same run = same plan).
        actions = []
        for rid in sorted(self.carried):
            actions.append(("dropoff", rid, self.requests[rid]["dropoff"]))
        for rid in sorted(self.unpicked):
            req = self.requests[rid]
            if self.current_weight + req["size_kg"] <= self.capacity + 1e-9: # Small tolerance so floating-point rounding (e.g. 14.999999) doesn't
                                                                             # wrongly reject a package that exactly fills capacity.
                actions.append(("pickup", rid, req["pickup"]))
        return actions

    def apply_action(self, action, request_id, target_building):
        """Update carried set, active weight, and current building."""
        # Carries out a move: updates the carried/unpicked sets, adds or subtracts
        # the package weight, and moves the courier to the target building.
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