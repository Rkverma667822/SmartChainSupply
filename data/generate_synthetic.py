# data/generate_synthetic.py
import csv, random, json, os
from datetime import datetime, timedelta

os.makedirs("data", exist_ok=True)

# routes.json
routes = [
  {"id":"R1","source":"Warehouse_A","destination":"Store_1","distance":120},
  {"id":"R2","source":"Warehouse_A","destination":"Store_2","distance":200},
  {"id":"R3","source":"Warehouse_B","destination":"Store_1","distance":150}
]
with open("data/routes.json","w") as f:
    json.dump(routes, f, indent=2)

# locations.json
locations = [
  {"id":"Warehouse_A","lat":22.28,"lon":82.01},
  {"id":"Warehouse_B","lat":22.30,"lon":82.05},
  {"id":"Store_1","lat":22.32,"lon":82.03},
  {"id":"Store_2","lat":22.35,"lon":82.07}
]
with open("data/locations.json","w") as f:
    json.dump(locations, f, indent=2)

# delays.csv
start_date_delays = datetime(2026, 4, 1) # Starting April 1st, 2026
with open("data/delays.csv","w",newline="") as f:
    w=csv.writer(f) 
    w.writerow(["route_id","date","traffic","weather","severity","delay_minutes"])
    for day in range(60): # 60 continuous days
        current_date = start_date_delays + timedelta(days=day)
        date_str = current_date.strftime("%Y-%m-%d")
        
        for r in ["R1","R2","R3"]:
            traffic=random.choices(["Low","Medium","High"],[0.5,0.3,0.2])[0]
            weather=random.choices(["Clear","Rain","Fog"],[0.6,0.3,0.1])[0]
            severity="None"
            delay=0
            if traffic=="High" or weather!="Clear":
                severity=random.choices(["Minor","Major"],[0.7,0.3])[0]
                delay=random.randint(10,60) if severity=="Major" else random.randint(5,25)
            w.writerow([r, date_str, traffic, weather, severity, delay])

# demand.csv time series per store
start_date_demand = datetime(2026, 1, 1) # Starting January 1st, 2026
with open("data/demand.csv","w",newline="") as f:
    w=csv.writer(f) 
    w.writerow(["store_id","date","demand"])
    for day in range(180): # 180 continuous days
        current_date = start_date_demand + timedelta(days=day)
        date_str = current_date.strftime("%Y-%m-%d")
        
        for s in ["Store_1","Store_2"]:
            base=200 if s=="Store_1" else 120
            seasonal = int(20 * (1 + random.uniform(-0.2,0.2)))
            noise = random.randint(-15,15)
            w.writerow([s, date_str, max(0, base + seasonal + noise)])