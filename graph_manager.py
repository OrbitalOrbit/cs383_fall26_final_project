import heapq

class CampusGraph:
    """Manages the campus adjacency dictionary and all-pairs Dijkstra tables."""
    # Stores the campus as a weighted graph and precomputes the shortest
    # distance between EVERY pair of buildings, so solvers can look up
    # "how far from X to Y" instantly instead of rerunning Dijkstra.

    def __init__(self, buildings, pathways):
        # Nested dict structure: building_id -> {neighbor_id: distance_m}
        # Builds the adjacency dict: adj[building] = {neighbor: distance_m}.
        # Paths are two-way, so each edge is added in both directions.
        # Then runs Dijkstra from every building (see _precompute_all_pairs).

        self.adj = {b["building_id"]: {} for b in buildings}
        for p in pathways:
            u, v, dist = p["building_a"], p["building_b"], float(p["distance_m"])
            self.adj[u][v] = dist
            self.adj[v][u] = dist

        self.distances = {}
        self.predecessors = {}
        self._precompute_all_pairs()

    def run_dijkstra(self, source):
        """Run Dijkstra's algorithm from one building using a min-heap."""
        # Standard Dijkstra with a min-heap (heapq).
        # Returns:
        #   dist[b] = shortest distance from source to b
        #   prev[b] = the building just before b on that shortest path (used later to rebuild the actual route)

        dist = {source: 0.0}
        prev = {source: None}
        pq = [(0.0, source)]
        visited = set()

        while pq:
            cur_dist, u = heapq.heappop(pq)
            if u in visited:
                continue
                # A building can be pushed onto the heap more than once with different
                # distances; skip the stale (longer) copies once it's been finalized.
            visited.add(u)

            for neighbor, weight in self.adj[u].items():
                new_dist = cur_dist + weight
                if neighbor not in dist or new_dist < dist[neighbor]:
                    dist[neighbor] = new_dist
                    prev[neighbor] = u
                    heapq.heappush(pq, (new_dist, neighbor))

        return dist, prev

    def _precompute_all_pairs(self):
        """Precompute the shortest paths for all 18 buildings once for O(1) queries."""
        # Runs Dijkstra once per building (18 runs) and caches the results.
        # Up-front cost: 18 x O(E log V). After that, every distance lookup is O(1).
        for building_id in self.adj:
            dist, prev = self.run_dijkstra(building_id)
            self.distances[building_id] = dist
            self.predecessors[building_id] = prev

    def get_distance(self, u, v):
        # O(1) lookup of the shortest walking distance from u to v.
        return self.distances[u][v]

    def get_path(self, u, v):
        """Reconstruct the full walkway sequence from u to v (useful for reports/visuals)."""
        # Rebuilds the actual sequence of buildings from u to v by following
        # predecessor links backward from v, then reversing. Only needed for
        # visuals/reporting; the solvers only use distances.
        path = []
        cur = v
        while cur is not None:
            path.append(cur)
            cur = self.predecessors[u].get(cur)
        path.reverse()
        return path