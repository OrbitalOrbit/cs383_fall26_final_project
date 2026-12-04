import heapq

class CampusGraph:
    """Manages the campus adjacency dictionary and all-pairs Dijkstra tables."""

    def __init__(self, buildings, pathways):
        # Nested dict structure: building_id -> {neighbor_id: distance_m}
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
        dist = {source: 0.0}
        prev = {source: None}
        pq = [(0.0, source)]
        visited = set()

        while pq:
            cur_dist, u = heapq.heappop(pq)
            if u in visited:
                continue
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
        for building_id in self.adj:
            dist, prev = self.run_dijkstra(building_id)
            self.distances[building_id] = dist
            self.predecessors[building_id] = prev

    def get_distance(self, u, v):
        return self.distances[u][v]

    def get_path(self, u, v):
        """Reconstruct the full walkway sequence from u to v (useful for reports/visuals)."""
        path = []
        cur = v
        while cur is not None:
            path.append(cur)
            cur = self.predecessors[u].get(cur)
        path.reverse()
        return path