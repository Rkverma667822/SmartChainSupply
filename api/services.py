import json
import joblib
from pathlib import Path
import sys

# Get the Root directory of the project
ROOT = Path(__file__).resolve().parents[1]

# Ensure the root is in the system path so we can import from 'utils'
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from utils.smart_reroute import build_graph, smart_reroute

# --- GLOBAL LOAD (Runs once when the server starts) ---
MODEL_PATH = ROOT / "models" / "delay_model.pkl"
META_PATH = ROOT / "models" / "delay_model_meta.json"

# We build the graph and load metadata here so it's ready for any request
G_GLOBAL = build_graph()

# -----------------------------
# Smart Route Service
# -----------------------------
def get_smart_route(source, target, traffic, weather):
    """
    Takes UI inputs and returns the best path using the ML-weighted graph.
    Note: 'severity' is removed to match our trained model features.
    """
    # Use the global graph G_GLOBAL to save memory and time
    result = smart_reroute(
        G_GLOBAL,
        source=source,
        target=target,
        traffic=traffic,
        weather=weather
    )

    return result

# -----------------------------
# Simulation Service
# -----------------------------
def run_simulation(traffic, weather):
    """
    Runs a test simulation for a fixed route.
    """
    result = smart_reroute(
        G_GLOBAL,
        source="Warehouse_A",
        target="Store_1",
        traffic=traffic,
        weather=weather
    )

    return result