import json
import networkx as nx
import joblib
import random
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models" / "delay_model.pkl"
META_PATH = ROOT / "models" / "delay_model_meta.json"

# Load model + metadata
model = joblib.load(MODEL_PATH)
with open(META_PATH) as f:
    meta = json.load(f)

# -----------------------------
# Build graph
# -----------------------------
def build_graph(routes_file=ROOT / "data" / "routes.json"):
    with open(routes_file) as f:
        routes = json.load(f)

    G = nx.Graph()

    for r in routes:
        G.add_edge(
            r["source"],
            r["destination"],
            distance=r["distance"]
        )

    return G

# -----------------------------
# Predict delay
# -----------------------------
def predict_delay(traffic, weather):
    maps = meta["mappings"]

    data = {
        "traffic": maps["traffic_map"].get(traffic, 1),
        "weather": maps["weather_map"].get(weather, 0)
    }

    # Dataframe must match the exact 2 features the model was trained on
    X = pd.DataFrame([data])  

    return float(model.predict(X)[0])
# -----------------------------
# Smart rerouting logic
# -----------------------------
def smart_reroute(G, source, target, traffic="Medium", weather="Clear"):
    delay = predict_delay(traffic, weather)

    # Apply weights to the graph edges based on predicted delay
    for u, v, d in G.edges(data=True):
        # Simulate different road types
        if "Hub" in u or "Hub" in v:
            # Hub routes are major highways: they only suffer 10% of the local delay
            d["weight"] = d["distance"] + (delay * 0.1)  
        else:
            # Direct city routes suffer 150% of the predicted traffic delay
            d["weight"] = d["distance"] + (delay * 1.5)  

    # Shortest path using networkx built-in Dijkstra
    path = nx.dijkstra_path(G, source, target, weight="weight")

    # Calculate final ETA
    eta = sum(G[u][v]["weight"] for u, v in zip(path[:-1], path[1:]))

    # Dynamically check if the AI actually chose a detour
    decision = "rerouted" if len(path) > 2 else "normal"

    return {
        "decision": decision,
        "path": path,
        "eta": round(eta, 2),
        "predicted_delay": round(delay, 2)
    }

# -----------------------------
# Test run
# -----------------------------
if __name__ == "__main__":
    G = build_graph()

    result = smart_reroute(
        G,
        source="Warehouse_A",
        target="Store_1",
        traffic="High",
        weather="Rain"
    )

    print("\n🚀 Smart Routing Result:")
    print(result)