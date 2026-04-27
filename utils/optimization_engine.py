import networkx as nx
from utils.smart_reroute import build_graph, predict_delay

# -----------------------------
# Optimization Engine
# -----------------------------
THRESHOLD = 20  # minutes

def compute_route_score(distance, delay):
    """
    Combine distance + delay into a single optimization score
    Lower score = better route
    """
    return distance + delay


def optimize_route(source, target, traffic, weather, severity="None"):
    G = build_graph()
    predicted_delay = predict_delay(traffic, weather, severity)

    # Use coefficients to balance distance vs. time
    alpha, beta = 0.6, 0.4 

    for u, v, d in G.edges(data=True):
        base_dist = d["distance"]
        
        # Apply your Hub logic
        multiplier = 0.8 if "Hub" in (u, v) else 1.5
        impact = predicted_delay * multiplier
        
        # Calculate balanced weight
        d["weight"] = (alpha * base_dist) + (beta * impact)

    try:
        # A* is often faster for geographic networks
        path = nx.astar_path(G, source, target, weight="weight")
    except nx.NetworkXNoPath:
        return {"decision": "blocked", "path": [], "eta": 0}

    # Rest of your logic...
    # Step 3: Find optimal path
    path = nx.dijkstra_path(G, source, target, weight="weight")

    # Step 4: Calculate ETA
    eta = sum(G[u][v]["weight"] for u, v in zip(path[:-1], path[1:]))

    # Step 5: Decision logic
    decision = "rerouted" if predicted_delay > THRESHOLD else "normal"

    return {
        "decision": decision,
        "path": path,
        "eta": round(eta, 2),
        "predicted_delay": round(predicted_delay, 2)
    }