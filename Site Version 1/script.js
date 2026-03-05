// ===== Utilitaires géographiques =====
function DToRad(d) { return d * Math.PI / 180; }

function distanceR(a, b) {
  const R = 6371;
  const dLat = DToRad(b.lat - a.lat);
  const dLon = DToRad(b.lng - a.lng);
  const s =
    Math.sin(dLat / 2) ** 2 +
    Math.cos(DToRad(a.lat)) * Math.cos(DToRad(b.lat)) *
    Math.sin(dLon / 2) ** 2;
  return 2 * R * Math.atan2(Math.sqrt(s), Math.sqrt(1 - s));
}
function computeDistanceForPath(pathIndices) {
  let dist = 0;
  for (let i = 0; i < pathIndices.length - 1; i++) {
    const a = cities[pathIndices[i]];
    const b = cities[pathIndices[i + 1]];
    dist += distanceR({ lat: a.lat, lng: a.lng }, { lat: b.lat, lng: b.lng });
  }
  return dist;
}
// ===== Icônes Leaflet =====
function makeNormalIcon() {
  return L.divIcon({ className: "marker-normal", iconSize: [14, 14] });
}
function makeSelectedIcon() {
  return L.divIcon({ className: "marker-selected", iconSize: [14, 14] });
}
function makeStartIcon() {
  return L.divIcon({ className: "marker-start", iconSize: [18, 18] });
}
function makeEndIcon() {
  return L.divIcon({ className: "marker-end", iconSize: [18, 18] });
}

// ===== Carte =====
const map = L.map("map", {
  zoomControl: true,
  attributionControl: false
}).setView([46.6, 2.0], 6);

L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 19
}).addTo(map);

// ===== Données côté front =====
let CITY_LIST = [];   
const cities = [];    
let visibleIndices = [];
let activePath = [];
let lineLayer = null;

// ===== Sélecteurs HTML =====
const cityCountInput  = document.getElementById("city-count");
const cityFilterInput = document.getElementById("city-filter");
const algoSelect      = document.getElementById("algo-select");
const btnRun          = document.getElementById("btn-run");
const btnClearPath    = document.getElementById("btn-clear-path");
const btnFocus        = document.getElementById("btn-focus");
const btnResetPoints  = document.getElementById("btn-reset-points");
const pathInfoEl      = document.getElementById("path-info");
const cliFullscreenBtn = document.getElementById("cli-fullscreen");
// Endpoints (peuvent être absents dans le HTML)
const useEndpointsCheckbox = document.getElementById("use-custom-endpoints");
const startCitySelect      = document.getElementById("start-city");
const endCitySelect        = document.getElementById("end-city");
const endpointsAvailable   = !!(useEndpointsCheckbox && startCitySelect && endCitySelect);

// CLI
const cliSection = document.getElementById("cli");
const cliToggle  = document.getElementById("cli-toggle");
const cliInput   = document.getElementById("cli-input");
const cliOutput  = document.getElementById("cli-output");

const sidebar      = document.getElementById("sidebar");
const toggleSidebar = document.getElementById("toggle-sidebar");
const floatingCalc  = document.getElementById("floating-calc");
const quickInfoEl   = document.getElementById("quick-info");

let sidebarCollapsed = false;

function getSelectedIndices() {
  return visibleIndices.filter(idx => cities[idx].isSelected);
}
function setCalculButtonsLoading(isLoading) {
  if (btnRun) {
    btnRun.disabled = isLoading;
    btnRun.classList.toggle("loading", isLoading);
    btnRun.textContent = isLoading ? "Calcul en cours..." : "Calculer";
  }
  if (floatingCalc) {
    floatingCalc.disabled = isLoading;
    floatingCalc.classList.toggle("loading", isLoading);
    floatingCalc.textContent = isLoading ? "Calcul en cours..." : "Calculer";
  }
}

// ===== Gestion villes / marqueurs =====
function rebuildCitiesFromList() {
  cities.forEach(c => {
    if (c.marker && map.hasLayer(c.marker)) {
      map.removeLayer(c.marker);
    }
  });
  cities.length = 0;

  CITY_LIST.forEach((data, idx) => {
    const city = {
      name: data.name,
      lat: data.lat,
      lng: data.lng,
      description: data.description || "",
      marker: null,
      isSelected: false
    };

    const marker = L.marker([city.lat, city.lng], {
      icon: makeNormalIcon()
    }).addTo(map);

    city.marker = marker;

    // Clic = sélection / désélection
    marker.on("click", () => onCityClicked(idx));

    if (city.description) {
      const tooltipHtml = `
        <b>${city.name}</b><br>
        <span style="font-size: 0.85em;">${city.description}</span>
      `;
      marker.bindTooltip(tooltipHtml, {
        permanent: false,
        direction: "top",
        opacity: 0.9
      });

      marker._hoverTimer = null;

      marker.on("mouseover", () => {
        marker._hoverTimer = setTimeout(() => {
          marker.openTooltip();
        }, 3000);
      });

      marker.on("mouseout", () => {
        if (marker._hoverTimer) {
          clearTimeout(marker._hoverTimer);
          marker._hoverTimer = null;
        }
        marker.closeTooltip();
      });
    }

    cities.push(city);
  });

  updateVisibleCitiesFromInput();
  updateEndpointSelects();
  refreshPathInfo();
}

async function loadCitiesFromBackend() {
  let n = parseInt(cityCountInput.value, 10);
  if (isNaN(n) || n < 2) n = 2;
  cityCountInput.value = n;

  let filter = "population";
  if (cityFilterInput && cityFilterInput.value) {
    filter = cityFilterInput.value;
  }

  try {
    const resp = await fetch(`/villes?n=${n}&filter=${encodeURIComponent(filter)}`);
    if (!resp.ok) {
      console.error("Erreur /villes :", resp.status);
      return;
    }
    const data = await resp.json();
    CITY_LIST = data;
    rebuildCitiesFromList();
  } catch (err) {
    console.error("Erreur fetch /villes :", err);
  }
}

// Villes visibles selon N
function updateVisibleCitiesFromInput() {
  let n = parseInt(cityCountInput.value, 10);
  if (isNaN(n) || n < 2) n = 2;
  if (n > CITY_LIST.length) n = CITY_LIST.length;
  cityCountInput.value = n;

  visibleIndices = Array.from({ length: n }, (_, i) => i);

  cities.forEach((c, idx) => {
    if (visibleIndices.includes(idx)) {
      if (!map.hasLayer(c.marker)) map.addLayer(c.marker);
      c.isSelected = false;
      c.marker.setIcon(makeNormalIcon());
    } else {
      if (map.hasLayer(c.marker)) map.removeLayer(c.marker);
      c.isSelected = false;
    }
  });

  activePath = [];
  clearLine();
  refreshPathInfo();
}

// Endpoints (si présents dans le HTML)
function updateEndpointSelects() {
  if (!endpointsAvailable) return;

  startCitySelect.innerHTML = '<option value="">-- Choisir --</option>';
  endCitySelect.innerHTML   = '<option value="">-- Choisir --</option>';

  let selectedIndices = visibleIndices.filter(idx => cities[idx].isSelected);

  if (selectedIndices.length < 2) {
    const opt1 = document.createElement("option");
    opt1.textContent = "Choisir au moins deux villes";
    startCitySelect.appendChild(opt1);

    const opt2 = document.createElement("option");
    opt2.textContent = "Choisir au moins deux villes";
    endCitySelect.appendChild(opt2);
  } else {
    selectedIndices.forEach(idx => {
      const c = cities[idx];
      const opt1 = document.createElement("option");
      opt1.value = idx;
      opt1.textContent = c.name;
      startCitySelect.appendChild(opt1);

      const opt2 = document.createElement("option");
      opt2.value = idx;
      opt2.textContent = c.name;
      endCitySelect.appendChild(opt2);
    });
  }
}

// ===== Affichage / tracé =====
function clearLine() {
  if (lineLayer) {
    map.removeLayer(lineLayer);
    lineLayer = null;
  }
}

function updateMarkerStyles() {
  cities.forEach((c, idx) => {
    if (!visibleIndices.includes(idx)) return;
    c.marker.setIcon(c.isSelected ? makeSelectedIcon() : makeNormalIcon());
  });
}

function refreshPathInfo() {
  if (!activePath.length) {
    pathInfoEl.innerHTML = "<em>Aucun chemin calculé pour l'instant.</em>";
    return;
  }

  let html = "";
  let totalDist = 0;

  for (let i = 0; i < activePath.length; i++) {
    const idx = activePath[i];
    const c = cities[idx];

    html += `
      <div>
        <strong>${i + 1}.</strong>
        ${c.name}
        <span style="font-size:11px;color:#6b7280;">
          (lat=${c.lat.toFixed(4)}, lng=${c.lng.toFixed(4)})
        </span>
      </div>
    `;

    if (i > 0) {
      const prev = cities[activePath[i - 1]];
      totalDist += distanceR(
        { lat: prev.lat, lng: prev.lng },
        { lat: c.lat,   lng: c.lng   }
      );
    }
  }

  html += `
    <hr/>
    <div style="font-size:12px;">
      Distance totale (approx. vol d'oiseau) :
      <strong>${totalDist.toFixed(2)} km</strong>
    </div>
  `;

  pathInfoEl.innerHTML = html;
}
function runAlgo(algo) {
  const selectedIndices = getSelectedIndices();

  if (selectedIndices.length < 2) {
    alert("Sélectionne au moins 2 villes parmi celles affichées avant de calculer.");
    return;
  }
  const LIMITS = {
    bruteforce: { max: 11, label: "Brute-Force" },
    branchbound: { max: 14, label: "Branch & Bound" },
  };

  const conf = LIMITS[algo];
  if (conf && selectedIndices.length > conf.max) {
    alert(
      `Impossible de lancer ${conf.label} avec ${selectedIndices.length} villes.\n\n` +
      `Cet algorithme est limité à ${conf.max} villes, ` +
      `sinon le temps de calcul serait trop long.`
    );
    return;
  }

  const coords = selectedIndices.map(index => [
    cities[index].lat,
    cities[index].lng
  ]);

  const queryString =
    "http://127.0.0.1:5000/recherche?alg=" + algo +
    "&cities=" + JSON.stringify([selectedIndices, coords]);
  setCalculButtonsLoading(true);
  fetch(queryString)
    .then((response) => {
      if (!response.ok) {
        throw new Error(`HTTP error: ${response.status}`);
      }
      return response.json();
    })
    .then((json) => {

      drawPath(json);
      const dist = computeDistanceForPath(json);

      const label =
        algo === "bruteforce" ? "Brute-Force" :
        algo === "branchbound" ? "Branch & Bound" :
        algo === "genetic" ? "Génétique" : algo;

      if (typeof sidebarCollapsed !== "undefined" && sidebarCollapsed && typeof quickInfoEl !== "undefined" && quickInfoEl) {
        quickInfoEl.innerHTML = `
          <div><strong>Villes :</strong> ${selectedIndices.length}</div>
          <div><strong>Distance approx :</strong> ${dist.toFixed(2)} km</div>
        `;
      }

      const queryVerif =
        "http://127.0.0.1:5000/verifier_distance?" +
        "cities=" + encodeURIComponent(JSON.stringify([selectedIndices, coords])) +
        "&path=" + encodeURIComponent(JSON.stringify(json));

      fetch(queryVerif)
        .then(r => r.json())
        .then(data => {
          if (!data || data.error) return;
      
        });
    })
    .catch(err => {
      console.error(err);
      alert("Erreur lors du calcul du chemin.");
    })
    .finally(() => {
      setCalculButtonsLoading(false);
    });
}
function drawPath(indices) {
  if (indices.length < 2) {
    alert("Veuillez sélectionner au moins 2 villes.");
    return;
  }

  activePath = [...indices];
  clearLine();

  const latlngs = activePath.map(idx => {
    const c = cities[idx];
    return L.latLng(c.lat, c.lng);
  });

  lineLayer = L.polyline(latlngs, { weight: 4, opacity: 0.9 }).addTo(map);
  map.fitBounds(lineLayer.getBounds(), { padding: [30, 30] });

  cities.forEach((c, idx) => {
    if (!visibleIndices.includes(idx)) return;

    if (idx === activePath[0]) {
      c.marker.setIcon(makeStartIcon());
    } else if (idx === activePath[activePath.length - 1]) {
      c.marker.setIcon(makeEndIcon());
    } else if (activePath.includes(idx)) {
      c.marker.setIcon(makeSelectedIcon());
    } else {
      c.marker.setIcon(makeNormalIcon());
    }
  });

  refreshPathInfo();
}

// ===== Sélection villes =====
function onCityClicked(cityIdx) {
  if (!visibleIndices.includes(cityIdx)) return;

  const city = cities[cityIdx];
  city.isSelected = !city.isSelected;

  activePath = [];
  clearLine();
  refreshPathInfo();
  updateMarkerStyles();
  updateEndpointSelects();
}

// ===== Boutons =====
btnRun.addEventListener("click", () => {
  const algo = algoSelect.value;

  let selectedIndices = visibleIndices.filter(idx => cities[idx].isSelected);

  if (selectedIndices.length < 2) {
    alert("Sélectionne au moins 2 villes parmi celles affichées avant de calculer.");
    return;
  }

  const LIMITS = {
    bruteforce: { max: 11, label: "Brute-Force" },
    branchbound: { max: 14, label: "Branch & Bound" },
  };

  const conf = LIMITS[algo];
  if (conf && selectedIndices.length > conf.max) {
    alert(
      `Impossible de lancer ${conf.label} avec ${selectedIndices.length} villes.\n\n` +
      `Cet algorithme est limité à ${conf.max} villes, ` +
      `sinon le temps de calcul serait trop long.`
    );
    return;
  }

  let orderedIndices = [...selectedIndices].sort((a, b) => a - b);
  if (algo !== "base") {
    const queryString =
      "http://127.0.0.1:5000/recherche?alg=" + algo +
      "&cities=" + JSON.stringify([
        selectedIndices,
        selectedIndices.map(index => [cities[index].lat, cities[index].lng])
      ]);

    setCalculButtonsLoading(true);

    fetch(queryString)
      .then((response) => {
        if (!response.ok) {
          throw new Error(`HTTP error: ${response.status}`);
        }
        return response.json();
      })
      .then((json) => {
        drawPath(json);

        const selected = visibleIndices.filter(i => cities[i].isSelected);
        const coords = selected.map(index => [cities[index].lat, cities[index].lng]);

        const queryVerif =
          "http://127.0.0.1:5000/verifier_distance?" +
          "cities=" + encodeURIComponent(JSON.stringify([selectedIndices, coords])) +
          "&path=" + encodeURIComponent(JSON.stringify(json));

        return fetch(queryVerif)
          .then(r => r.json())
          .then(data => {
            if (!data || data.error) return;

            const local = data.local_distance_km?.toFixed(2);
            const api   = data.api_distance_km?.toFixed(2);
            const acc   = data.accuracy_percent?.toFixed(2);

            const block = document.createElement("div");
            block.style = "margin-top:10px;font-size:12px;padding:8px;border:1px solid #ddd;border-radius:0";

            block.innerHTML = `
              <div><strong>Différence entre Vol D'oiseau et Réel</strong></div>
              <div>Distance locale : <strong>${local} km</strong></div>
              <div>Distance API : <strong>${api} km</strong></div>
              <div>Cohérence : <strong>${acc} %</strong></div>
            `;
            pathInfoEl.appendChild(block);
          });
      })
      .catch(err => {
        console.error(err);
        alert("Erreur lors du calcul du chemin.");
      })
      .finally(() => {

        setCalculButtonsLoading(false);
      });

  } else {
    drawPath(orderedIndices);
  }
});

btnClearPath.addEventListener("click", () => {
  clearLine();
  activePath = [];
  refreshPathInfo();
  updateMarkerStyles();
});

btnFocus.addEventListener("click", () => {
  let indices = [];

  if (activePath.length) {
    indices = [...activePath];
  } else if (visibleIndices.length) {
    indices = [...visibleIndices];
  } else {
    alert("Aucune ville à afficher.");
    return;
  }

  const latlngs = indices.map(idx => {
    const c = cities[idx];
    return L.latLng(c.lat, c.lng);
  });

  const group = L.featureGroup(latlngs.map(ll => L.marker(ll)));
  map.fitBounds(group.getBounds(), { padding: [30, 30] });
});

btnResetPoints.addEventListener("click", () => {
  cities.forEach((c, idx) => {
    c.isSelected = false;
    if (visibleIndices.includes(idx)) {
      c.marker.setIcon(makeNormalIcon());
    }
  });
  activePath = [];
  clearLine();
  refreshPathInfo();
  updateEndpointSelects();
  updateMarkerStyles();
});

// ===== CLI =====
function cliPrint(line = "") {
  const div = document.createElement("div");
  div.textContent = line;
  cliOutput.appendChild(div);
  cliOutput.scrollTop = cliOutput.scrollHeight;
}
function cliHandleHelp() {
  cliPrint("Commandes disponibles :");
  cliPrint("  help         : affiche cette aide");
  cliPrint("  list-villes  : liste des villes du catalogue");
}
function cliHandleListVilles() {
  cliPrint("Villes disponibles (ordre ~filtre choisi) :");
  cities.forEach((c, idx) => {
    cliPrint(`  ${idx + 1}. ${c.name} (lat=${c.lat}, lng=${c.lng})`);
  });
}
function handleCliLine(line) {
  const trimmed = line.trim();
  if (!trimmed) return;
  cliPrint("> " + trimmed);

  fetch("/cli", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ command: trimmed }),
  })
    .then((r) => r.json())
    .then((data) => {
      if (data.error) {
        cliPrint("[erreur] " + data.error);
      }
      if (data.output) {
        data.output.split("\n").forEach((l) => {
          if (l.trim() !== "") cliPrint(l);
        });
      }
    })
    .catch((err) => {
      console.error(err);
      cliPrint("[erreur] Problème réseau avec /cli");
    });
}
cliToggle.addEventListener("click", () => {
  const isOpen = cliSection.classList.toggle("open");
  cliToggle.textContent = isOpen ? "Masquer" : "Afficher";
  if (isOpen && !cliOutput.hasChildNodes()) {
    cliPrint("Tape une commande (help, list-villes, ...)");
  }
});
if (cliFullscreenBtn) {
  cliFullscreenBtn.addEventListener("click", () => {
    const isFullscreen = cliSection.classList.toggle("cli-fullscreen");
    if (isFullscreen) {
      cliSection.classList.add("open");
      cliToggle.textContent = "Masquer";
      cliFullscreenBtn.textContent = "Quitter plein écran";
    } else {
      cliFullscreenBtn.textContent = "Plein écran";
    }
  });
}
cliInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter") {
    const line = cliInput.value;
    if (!line.trim()) return;
    cliInput.value = "";
    handleCliLine(line); 
  }
});
if (toggleSidebar && sidebar) {
  sidebarCollapsed = false;
  toggleSidebar.classList.remove("collapsed");
  if (floatingCalc) {
    floatingCalc.style.display = "none"; 
  }

  toggleSidebar.addEventListener("click", () => {
    sidebarCollapsed = !sidebarCollapsed;

    if (sidebarCollapsed) {
      sidebar.classList.add("sidebar-collapsed");
      toggleSidebar.classList.add("collapsed");
      if (floatingCalc) {
        floatingCalc.style.display = "block";
      }
    } else {
      sidebar.classList.remove("sidebar-collapsed");
      toggleSidebar.classList.remove("collapsed");
      if (floatingCalc) {
        floatingCalc.style.display = "none";
      }
    }
  setTimeout(() => {
      map.invalidateSize();
    }, 300);
  });
}

if (floatingCalc) {
  floatingCalc.addEventListener("click", () => {
    const selectedIndices = getSelectedIndices();
    const n = selectedIndices.length;

    if (n < 2) {
      alert("Sélectionne au moins 2 villes sur la carte avant de calculer.");
      return;
    }

    let algo;
    if (n <= 11) {
      algo = "bruteforce";
    } else if (n <= 14) {
      algo = "branchbound";
    } else {
      algo = "genetic";
    }
    runAlgo(algo);
  });
}
// ===== Initialisation =====
if (cityCountInput) {
  cityCountInput.addEventListener("change", loadCitiesFromBackend);
}
if (cityFilterInput) {
  cityFilterInput.addEventListener("change", loadCitiesFromBackend);
}

// Charge les villes au démarrage
loadCitiesFromBackend();
refreshPathInfo();

