// script.js
let chart;

function initChart() {
  const ctx = document.getElementById("etaChart").getContext("2d");
  chart = new Chart(ctx, {
    type: "line",
    data: {
      labels: [],
      datasets: [
        { 
          label: "Baseline ETA (No Delay)", 
          borderColor: "blue", 
          backgroundColor: "rgba(0,0,255,0.1)",
          pointStyle: "circle",
          fill: false, 
          data: [] 
        },
        { 
          label: "AI ETA (Predicted)", 
          borderColor: "orange", 
          backgroundColor: "rgba(255,165,0,0.1)",
          pointStyle: "triangle",
          fill: false, 
          data: [] 
        },
        { 
          label: "Actual Reroute ETA", 
          borderColor: "green", 
          backgroundColor: "rgba(0,128,0,0.1)",
          pointStyle: "rect",
          fill: false, 
          data: [] 
        }
      ]
    },
    options: {
      responsive: true,
      animation: {
        duration: 800,
        easing: "easeOutQuart"
      },
      plugins: { 
        legend: { position: "bottom" },
        title: { 
          display: true, 
          text: "ETA Comparison Over Simulation Cycles",
          font: { size: 18 }
        }
      },
      scales: {
        x: {
          title: { display: true, text: "Simulation Cycles" }
        },
        y: {
          title: { display: true, text: "ETA (minutes)" },
          beginAtZero: false 
        }
      }
    }
  });
}
// setInterval(runSimulation, 5000);
async function runSimulation() {
  const source = document.getElementById("source").value;
  const target = document.getElementById("target").value;
  const traffic = document.getElementById("traffic").value;
  const weather = document.getElementById("weather").value;

  try {
    // ✅ FIX 1: URL matches your Python @app.route("/api/v1/optimize-route")
    const res = await fetch("http://127.0.0.1:5000/api/v1/optimize-route", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      // ✅ FIX 2: Sending 'source' and 'target' to match your Python data["source"]
      body: JSON.stringify({
        source: source,
        target: target,
        traffic: traffic,
        weather: weather
      })
    });

    if (!res.ok) {
      throw new Error(`Server error: ${res.status}`);
    }

    const responseJson = await res.json();
    
    // ✅ FIX 3: Accessing .data because your Python returns {"status": "success", "data": result}
    const result = responseJson.data; 
    
    // Update output panel
    document.getElementById("result").innerHTML =
      `<strong>Decision:</strong> ${result.decision.toUpperCase()}<br>
       <strong>Path:</strong> ${result.path.join(" → ")}<br>
       <strong>ETA:</strong> ${result.eta} mins<br>
       <strong>Predicted Delay:</strong> ${result.predicted_delay} mins`;

    // Update chart logic
    const cycle = chart.data.labels.length + 1;
    chart.data.labels.push("Cycle " + cycle);
    chart.data.datasets[0].data.push(result.eta - result.predicted_delay); 
    chart.data.datasets[1].data.push(result.eta + (result.decision === "normal" ? result.predicted_delay : 0)); 
    chart.data.datasets[2].data.push(result.eta); 

    if (chart.data.labels.length > 15) {
      chart.data.labels.shift();
      chart.data.datasets.forEach(ds => ds.data.shift());
    }

    chart.update();

  } catch (error) {
    // This displays the error in your UI if the server isn't running
    document.getElementById("result").innerHTML = `<span style="color:red;">Error: ${error.message}. Is your Python server running?</span>`;
    console.error("Fetch error:", error);
  }
}

// ---------- GLOBALS ----------
let map;
let routeLine = null;
let truckMarker = null;
let markersLayer = null;

// 📍 Locations (must match your backend node names)
const locations = {
  "Warehouse_A": [22.28, 82.01],
  "Hub_1": [22.30, 82.03],
  "Hub_2": [22.32, 82.05],
  "Store_1": [22.34, 82.07],
  "Store_2": [22.36, 82.09]
};

// ---------- INIT MAP ----------
function initMap() {
  map = L.map('map').setView([22.30, 82.03], 11);

  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '© OpenStreetMap'
  }).addTo(map);

  // markers group (so we can clear easily if needed)
  markersLayer = L.layerGroup().addTo(map);

  // add node markers
  Object.entries(locations).forEach(([name, latlng]) => {
    L.marker(latlng).bindPopup(`<b>${name}</b>`).addTo(markersLayer);
  });
}

// ---------- DRAW ROUTE ----------
function drawRoute(path, decision) {
  if (!map) return;

  // clear previous route
  if (routeLine) map.removeLayer(routeLine);
  if (truckMarker) map.removeLayer(truckMarker);

  // convert node names → coords
  const coords = path
    .map(n => locations[n])
    .filter(Boolean);

  if (coords.length < 2) return;

  const color = decision === "rerouted" ? "red" : "green";

  routeLine = L.polyline(coords, {
    color: color,
    weight: 6,
    opacity: 0.9
  }).addTo(map);

  map.fitBounds(routeLine.getBounds(), { padding: [30, 30] });

  animateTruck(coords);
}

// ---------- TRUCK ANIMATION ----------
function animateTruck(coords) {
  let i = 0;

  // custom truck icon (optional)
  const truckIcon = L.icon({
    iconUrl: "https://cdn-icons-png.flaticon.com/512/743/743922.png",
    iconSize: [32, 32],
    iconAnchor: [16, 16]
  });

  truckMarker = L.marker(coords[0], { icon: truckIcon }).addTo(map);

  const step = () => {
    if (i >= coords.length) return;
    truckMarker.setLatLng(coords[i]);
    i++;
    setTimeout(step, 800);
  };

  step();
}

// ---------- HOOK INTO YOUR EXISTING FLOW ----------
// Inside your existing runSimulation() after you get `result`:

// drawRoute(result.path, result.decision);

// ---------- INIT ----------
window.addEventListener("load", () => {
  initMap();
});

if (result.decision === "rerouted") {
  alert("⚠️ Traffic detected! Route optimized.");
}
window.onload = initChart;