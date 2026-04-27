import time
import random
import json
from smart_reroute import build_graph, smart_reroute

# -----------------------------
# Real-Time Simulation
# -----------------------------
def realtime_simulation(cycles=10, interval=3):
    G = build_graph()
    print("🔄 Starting Real-Time Supply Chain Simulation...\n")

    for i in range(cycles):
        # Random traffic and weather each cycle 
        # (Severity is removed as the model does not use it)
        traffic = random.choice(["Low", "Medium", "High"])
        weather = random.choice(["Clear", "Rain", "Fog"])

        # Pass only the valid features to the routing engine
        result = smart_reroute(
            G,
            source="Warehouse_A",
            target="Store_1",
            traffic=traffic,
            weather=weather
        )

        print(f"Cycle {i+1} - Conditions: Traffic [{traffic}], Weather [{weather}]")
        print(json.dumps(result, indent=2))
        print("-" * 40)

        time.sleep(interval)  # wait before next cycle

# -----------------------------
# Run Simulation
# -----------------------------
if __name__ == "__main__":
    # 10 cycles, update every 3 seconds
    realtime_simulation(cycles=10, interval=3)