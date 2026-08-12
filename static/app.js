/**
 * MIRAI AI GUARDIAN - ADVANCED COMMAND & CONTROL FRONTEND ENGINE
 * Dual Dispatch Pipeline: Road Accidents, Collapses, Medical AED, Violence & Police PCR.
 */

// ============================================================================
// GLOBAL STATE
// ============================================================================
const STATE = {
    activeCameraId: "LIVE_LOCAL",
    cameras: [],
    policeUnits: [],
    ambulances: [],
    hospitals: [],
    activeAlert: null,
    incidentHistory: [],
    soundEnabled: true,
    wsConnected: false,
    map: null,
    mapMarkers: {
        cameras: {},
        police: {},
        ambulances: {},
        incident: null,
        routePolyline: null,
        ambPolyline: null
    }
};

// ============================================================================
// AUDIO ALARM SYNTHESIZER (WEB AUDIO API)
// ============================================================================
let audioCtx = null;

function playAlertSound(type = "CRITICAL") {
    if (!STATE.soundEnabled) return;
    try {
        if (!audioCtx) {
            audioCtx = new (window.AudioContext || window.webkitAudioContext)();
        }
        if (audioCtx.state === "suspended") {
            audioCtx.resume();
        }

        const now = audioCtx.currentTime;
        const osc = audioCtx.createOscillator();
        const gain = audioCtx.createGain();

        osc.type = "sawtooth";
        osc.frequency.setValueAtTime(880, now);
        osc.frequency.linearRampToValueAtTime(1250, now + 0.15);
        osc.frequency.linearRampToValueAtTime(880, now + 0.3);
        osc.frequency.linearRampToValueAtTime(1250, now + 0.45);

        gain.gain.setValueAtTime(0.3, now);
        gain.gain.exponentialRampToValueAtTime(0.01, now + 0.6);

        osc.connect(gain);
        gain.connect(audioCtx.destination);

        osc.start(now);
        osc.stop(now + 0.6);
    } catch (e) {
        console.warn("Audio synthesis error:", e);
    }
}

// ============================================================================
// INITIALIZATION
// ============================================================================
document.addEventListener("DOMContentLoaded", () => {
    initMap();
    initWebSocket();
    fetchInitialData();
    setupEventListeners();
    startClock();
});

// ============================================================================
// CLOCK & STATUS
// ============================================================================
function startClock() {
    const clockEl = document.getElementById("hud-clock");
    setInterval(() => {
        const d = new Date();
        if (clockEl) {
            clockEl.textContent = d.toLocaleTimeString() + " IST";
        }
    }, 1000);
}

// ============================================================================
// WEBSOCKET CLIENT
// ============================================================================
let ws = null;

function initWebSocket() {
    const wsProtocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const wsUrl = `${wsProtocol}//${window.location.host}/ws/police`;

    console.log(`Connecting to WebSocket: ${wsUrl}`);
    ws = new WebSocket(wsUrl);

    ws.onopen = () => {
        console.log("🟢 WebSocket Connected to Command Center Hub");
        STATE.wsConnected = true;
        updateWsIndicator(true);
    };

    ws.onmessage = (event) => {
        try {
            const data = JSON.parse(event.data);
            handleWsMessage(data);
        } catch (e) {
            console.error("WS Parse Error:", e);
        }
    };

    ws.onclose = () => {
        console.log("🔴 WebSocket Disconnected. Retrying in 3s...");
        STATE.wsConnected = false;
        updateWsIndicator(false);
        setTimeout(initWebSocket, 3000);
    };

    ws.onerror = (err) => {
        console.error("WS Error:", err);
    };
}

function updateWsIndicator(connected) {
    const dot = document.getElementById("ws-status-dot");
    const text = document.getElementById("ws-status-text");
    if (dot && text) {
        dot.className = `status-dot ${connected ? "" : "alert"}`;
        text.textContent = connected ? "ONLINE" : "RECONNECTING";
    }
}

function handleWsMessage(msg) {
    console.log("WS Incoming:", msg);

    if (msg.event === "INITIAL_STATE") {
        STATE.cameras = msg.cameras || [];
        STATE.policeUnits = msg.police_units || [];
        STATE.ambulances = msg.ambulances || [];
        STATE.hospitals = msg.hospitals || [];
        renderCameraTabs();
        renderMapMarkers();
        updateMetrics();
    } else if (msg.event === "THREAT_ALERT") {
        onThreatReceived(msg);
    } else if (msg.event === "TRACK_RESOLVED") {
        onTrackResolved(msg.track_id);
    }
}

// ============================================================================
// REST API DATA LOADER
// ============================================================================
async function fetchInitialData() {
    try {
        const [camsRes, policeRes, ambRes, hospRes, tracksRes] = await Promise.all([
            fetch("/api/cameras"),
            fetch("/api/police-units"),
            fetch("/api/ambulances"),
            fetch("/api/hospitals"),
            fetch("/api/tracks")
        ]);

        const camsData = await camsRes.json();
        const policeData = await policeRes.json();
        const ambData = await ambRes.json();
        const hospData = await hospRes.json();
        const tracksData = await tracksRes.json();

        STATE.cameras = camsData.cameras || [];
        STATE.policeUnits = policeData.police_units || [];
        STATE.ambulances = ambData.ambulances || [];
        STATE.hospitals = hospData.hospitals || [];

        renderCameraTabs();
        renderMapMarkers();
        updateMetrics();

        if (tracksData.tracks && tracksData.tracks.length > 0) {
            const active = tracksData.tracks.find(t => t.status === "ACTIVE");
            if (active) onThreatReceived(active);
        }
    } catch (e) {
        console.error("Failed to fetch initial data:", e);
    }
}

// ============================================================================
// CAMERA TABS & VIDEO STREAMING
// ============================================================================
function renderCameraTabs() {
    const container = document.getElementById("camera-tabs-container");
    if (!container) return;

    container.innerHTML = "";

    STATE.cameras.forEach(cam => {
        const tab = document.createElement("button");
        tab.className = `camera-tab ${cam.id === STATE.activeCameraId ? "active" : ""}`;
        tab.id = `tab-${cam.id}`;
        tab.innerHTML = `
            <span>📷</span>
            <span>${cam.id}</span>
            <small style="color: var(--text-muted);">(${cam.district})</small>
        `;
        tab.onclick = () => switchCamera(cam.id);
        container.appendChild(tab);
    });
}

function switchCamera(cameraId) {
    STATE.activeCameraId = cameraId;
    const cam = STATE.cameras.find(c => c.id === cameraId) || {};

    document.querySelectorAll(".camera-tab").forEach(t => t.classList.remove("active"));
    const activeTab = document.getElementById(`tab-${cameraId}`);
    if (activeTab) activeTab.classList.add("active");

    const streamImg = document.getElementById("main-video-stream");
    if (streamImg) {
        streamImg.src = `/camera/live?camera_id=${cameraId}&t=${Date.now()}`;
    }

    const nameEl = document.getElementById("hud-cam-name");
    const locEl = document.getElementById("hud-cam-loc");
    if (nameEl) nameEl.textContent = cam.name || cameraId;
    if (locEl) locEl.textContent = `${cam.district || "Tamil Nadu"} | Lat: ${cam.lat || "13.0827"}, Lon: ${cam.lon || "80.2707"}`;

    if (STATE.map && cam.lat && cam.lon) {
        STATE.map.flyTo([cam.lat, cam.lon], 14, { duration: 1.2 });
    }
}

// ============================================================================
// INTERACTIVE TAMIL NADU MAP (LEAFLET)
// ============================================================================
function initMap() {
    STATE.map = L.map("tn-map", {
        zoomControl: true,
        attributionControl: false
    }).setView([11.5000, 78.5000], 7);

    L.tileLayer("https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png", {
        maxZoom: 19,
        subdomains: "abcd"
    }).addTo(STATE.map);
}

function renderMapMarkers() {
    if (!STATE.map) return;

    // 1. Render Cameras
    Object.values(STATE.mapMarkers.cameras).forEach(m => m.remove());
    STATE.mapMarkers.cameras = {};

    STATE.cameras.forEach(cam => {
        if (!cam.lat || !cam.lon) return;
        const isAlert = STATE.activeAlert && STATE.activeAlert.camera_id === cam.id;
        const color = isAlert ? "#ff3355" : "#00e699";

        const iconHtml = `
            <div style="
                width: 24px; height: 24px; border-radius: 50%;
                background: ${color}; border: 2px solid #fff;
                display: flex; align-items: center; justify-content: center;
                box-shadow: 0 0 12px ${color}; font-size: 12px; cursor: pointer;
            ">📷</div>
        `;

        const customIcon = L.divIcon({ html: iconHtml, className: "cam-marker", iconSize: [24, 24] });
        const marker = L.marker([cam.lat, cam.lon], { icon: customIcon }).addTo(STATE.map);
        marker.bindPopup(`
            <div style="padding: 6px; font-size: 12px; line-height: 1.4;">
                <strong style="color: var(--accent-cyan);">${cam.name}</strong><br>
                <span>Zone: ${cam.zone}</span><br>
                <span>Station: ${cam.police_station}</span><br>
                <button onclick="switchCamera('${cam.id}')" style="
                    margin-top: 8px; width: 100%; padding: 4px; background: var(--accent-cyan);
                    color: #000; border: none; border-radius: 4px; font-weight: 700; cursor: pointer;
                ">👁️ View Live Feed</button>
            </div>
        `);
        STATE.mapMarkers.cameras[cam.id] = marker;
    });

    // 2. Render Police Patrol PCRs
    Object.values(STATE.mapMarkers.police).forEach(m => m.remove());
    STATE.mapMarkers.police = {};

    STATE.policeUnits.forEach(unit => {
        if (!unit.lat || !unit.lon) return;
        const iconHtml = `
            <div style="
                width: 26px; height: 26px; border-radius: 6px;
                background: #0088ff; border: 2px solid #fff;
                display: flex; align-items: center; justify-content: center;
                box-shadow: 0 0 12px #0088ff; font-size: 13px; cursor: pointer;
            ">🚓</div>
        `;
        const customIcon = L.divIcon({ html: iconHtml, className: "police-marker", iconSize: [26, 26] });
        const marker = L.marker([unit.lat, unit.lon], { icon: customIcon }).addTo(STATE.map);
        marker.bindPopup(`
            <div style="padding: 6px; font-size: 12px; line-height: 1.4;">
                <strong style="color: #4facfe;">🚓 ${unit.name}</strong><br>
                <span>Vehicle: ${unit.vehicle_no}</span><br>
                <span>Officer: ${unit.officer_in_charge}</span><br>
                <span>Phone: ${unit.phone}</span>
            </div>
        `);
        STATE.mapMarkers.police[unit._id] = marker;
    });

    // 3. Render 108 Ambulances
    Object.values(STATE.mapMarkers.ambulances).forEach(m => m.remove());
    STATE.mapMarkers.ambulances = {};

    STATE.ambulances.forEach(amb => {
        if (!amb.lat || !amb.lon) return;
        const iconHtml = `
            <div style="
                width: 26px; height: 26px; border-radius: 6px;
                background: #ffb703; border: 2px solid #fff;
                display: flex; align-items: center; justify-content: center;
                box-shadow: 0 0 12px #ffb703; font-size: 13px; cursor: pointer;
            ">🚑</div>
        `;
        const customIcon = L.divIcon({ html: iconHtml, className: "amb-marker", iconSize: [26, 26] });
        const marker = L.marker([amb.lat, amb.lon], { icon: customIcon }).addTo(STATE.map);
        marker.bindPopup(`
            <div style="padding: 6px; font-size: 12px; line-height: 1.4;">
                <strong style="color: #ffb703;">🚑 ${amb.vehicle_no}</strong><br>
                <span>Type: ${amb.type}</span><br>
                <span>Driver: ${amb.driver} (${amb.phone})</span><br>
                <span>Hospital: ${amb.hospital_affiliation}</span>
            </div>
        `);
        STATE.mapMarkers.ambulances[amb.ambulance_id] = marker;
    });
}

// ============================================================================
// THREAT ALERT & DUAL DISPATCH HANDLING
// ============================================================================
function onThreatReceived(alertData) {
    STATE.activeAlert = alertData;
    playAlertSound("CRITICAL");

    // Voice Speech Output (TTS)
    if (STATE.soundEnabled && "speechSynthesis" in window) {
        try {
            window.speechSynthesis.cancel();
            const plateSpoken = alertData.license_plate ? `Involved vehicle plate number: ${alertData.license_plate.split('').join(' ')}.` : '';
            const ttsMessage = `Emergency Alert. ${alertData.threat_type.replace('_', ' ')} detected at ${alertData.camera_name || 'surveillance grid'}. ${plateSpoken} Ambulance and Police patrol dispatched.`;
            const utterance = new SpeechSynthesisUtterance(ttsMessage);
            utterance.rate = 1.05;
            utterance.pitch = 1.0;
            window.speechSynthesis.speak(utterance);
        } catch (e) {
            console.warn("Browser TTS error:", e);
        }
    }

    // Highlight Camera Tab & Switch Stream
    document.querySelectorAll(".camera-tab").forEach(t => t.classList.remove("threat-alert"));
    const camTab = document.getElementById(`tab-${alertData.camera_id}`);
    if (camTab) camTab.classList.add("threat-alert");

    switchCamera(alertData.camera_id);

    // Update Alert Panel
    const alertBox = document.getElementById("active-alert-box");
    const badgeEl = document.getElementById("alert-badge-type");
    const descEl = document.getElementById("alert-desc-text");
    const camEl = document.getElementById("alert-cam-id");
    const sevEl = document.getElementById("alert-severity");
    const timeEl = document.getElementById("alert-time");
    
    // Medical Elements
    const medCard = document.getElementById("card-medical-dispatch");
    const ambUnitEl = document.getElementById("alert-amb-unit");
    const ambDriverEl = document.getElementById("alert-amb-driver");
    const hospEl = document.getElementById("alert-hospital-res");
    const aedEl = document.getElementById("alert-aed-info");

    // Police Elements
    const policeCard = document.getElementById("card-police-dispatch");
    const policeUnitEl = document.getElementById("alert-police-unit");
    const policePhoneEl = document.getElementById("alert-police-phone");
    const navRouteBtn = document.getElementById("btn-nav-route");
    const evidenceImg = document.getElementById("alert-evidence-img");

    // Vehicle Plate ANPR Elements
    const vehCard = document.getElementById("card-vehicle-plate");
    const vehPlateEl = document.getElementById("alert-vehicle-plate-num");
    const vehTypeEl = document.getElementById("alert-vehicle-type-desc");

    if (alertBox) alertBox.className = "alert-box";
    if (badgeEl) {
        badgeEl.textContent = `🚨 ${alertData.threat_type || "EMERGENCY"}`;
        badgeEl.className = "badge-threat";
    }
    if (descEl) descEl.textContent = alertData.description || "Critical emergency detected";
    if (camEl) camEl.textContent = `${alertData.camera_id} (${alertData.camera_name || "Tamil Nadu"})`;
    if (sevEl) sevEl.textContent = alertData.severity || "CRITICAL";
    if (timeEl) timeEl.textContent = new Date().toLocaleTimeString();

    // Show Vehicle Plate if available
    if (vehCard) {
        if (alertData.license_plate) {
            vehCard.style.display = "block";
            if (vehPlateEl) vehPlateEl.textContent = alertData.license_plate;
            if (vehTypeEl) vehTypeEl.textContent = `Vehicle Type: ${alertData.vehicle_type || "MOTOR VEHICLE"} • Impact Zone: Coordinates Matched`;
        } else {
            vehCard.style.display = "none";
        }
    }

    // Show Medical Card if Road Accident or Medical Collapse
    const isMedical = (alertData.threat_type === "ROAD_ACCIDENT" || alertData.threat_type === "FALL_COLLAPSE" || alertData.category === "MEDICAL_TRAUMA");
    if (medCard) {
        medCard.style.display = isMedical ? "block" : "none";
        if (ambUnitEl) ambUnitEl.textContent = `${alertData.assigned_ambulance || "TN-01-AMB-108"} (ACLS Trauma Unit)`;
        if (ambDriverEl) ambDriverEl.textContent = `Driver: ${alertData.ambulance_driver || "108 Driver"} • Phone: ${alertData.ambulance_phone || "+91-108"}`;
        if (hospEl) hospEl.textContent = `🏥 Reserved: ${alertData.reserved_hospital || "Rajiv Gandhi General Hospital"} (ICU Bed Confirmed)`;
        if (aedEl) aedEl.textContent = `⚡ Nearest AED: ${alertData.nearest_aed || "Station Public AED Kiosk"}`;
    }

    // Populate Police Unit
    if (policeCard) {
        policeCard.style.display = "block";
        if (policeUnitEl) policeUnitEl.textContent = alertData.assigned_police || "Chennai Police PCR Alpha";
        if (policePhoneEl) policePhoneEl.textContent = `${alertData.police_phone || "+91-44-23452300"} • Status: DISPATCHED EN ROUTE`;
    }

    // Google Maps Live Route
    if (navRouteBtn && alertData.location) {
        const destLat = alertData.location.lat || 13.0827;
        const destLon = alertData.location.lon || 80.2707;
        navRouteBtn.href = `https://www.google.com/maps/dir/?api=1&destination=${destLat},${destLon}`;
        navRouteBtn.style.display = "flex";
    }

    // Evidence Photo
    if (evidenceImg) {
        if (alertData.photo) {
            evidenceImg.src = `data:image/jpeg;base64,${alertData.photo}`;
            evidenceImg.style.display = "block";
        } else {
            evidenceImg.style.display = "none";
        }
    }

    addToIncidentFeed(alertData);
    drawMapEmergencyRoute(alertData);
    updateMetrics();
}

function drawMapEmergencyRoute(alertData) {
    if (!STATE.map || !alertData.location) return;

    const lat = alertData.location.lat;
    const lon = alertData.location.lon;

    if (STATE.mapMarkers.incident) STATE.mapMarkers.incident.remove();
    if (STATE.mapMarkers.routePolyline) STATE.mapMarkers.routePolyline.remove();
    if (STATE.mapMarkers.ambPolyline) STATE.mapMarkers.ambPolyline.remove();

    const radarHtml = `
        <div style="position: relative; width: 44px; height: 44px;">
            <div style="
                position: absolute; inset: 0; border-radius: 50%;
                background: rgba(255, 51, 85, 0.4); animation: pulse-red 0.8s infinite;
            "></div>
            <div style="
                position: absolute; top: 11px; left: 11px; width: 22px; height: 22px;
                border-radius: 50%; background: #ff3355; border: 2px solid #fff;
                display: flex; align-items: center; justify-content: center; font-size: 11px;
            ">🚨</div>
        </div>
    `;

    const radarIcon = L.divIcon({ html: radarHtml, className: "radar-icon", iconSize: [44, 44] });
    STATE.mapMarkers.incident = L.marker([lat, lon], { icon: radarIcon }).addTo(STATE.map);

    const boundsPoints = [[lat, lon]];

    // Draw Police Route (Cyan)
    const assignedPolice = STATE.policeUnits.find(u => u.name === alertData.assigned_police) || STATE.policeUnits[0];
    if (assignedPolice && assignedPolice.lat && assignedPolice.lon) {
        boundsPoints.push([assignedPolice.lat, assignedPolice.lon]);
        STATE.mapMarkers.routePolyline = L.polyline([[assignedPolice.lat, assignedPolice.lon], [lat, lon]], {
            color: "#00f2fe",
            weight: 3,
            dashArray: "6, 8",
            opacity: 0.9
        }).addTo(STATE.map);
    }

    // Draw Ambulance Route (Yellow)
    const assignedAmb = STATE.ambulances[0];
    if (assignedAmb && assignedAmb.lat && assignedAmb.lon) {
        boundsPoints.push([assignedAmb.lat, assignedAmb.lon]);
        STATE.mapMarkers.ambPolyline = L.polyline([[assignedAmb.lat, assignedAmb.lon], [lat, lon]], {
            color: "#ffb703",
            weight: 3,
            dashArray: "4, 6",
            opacity: 0.9
        }).addTo(STATE.map);
    }

    STATE.map.fitBounds(L.latLngBounds(boundsPoints), { padding: [50, 50] });
}

function onTrackResolved(trackId) {
    if (STATE.activeAlert && STATE.activeAlert.track_id === trackId) {
        STATE.activeAlert = null;

        const alertBox = document.getElementById("active-alert-box");
        const badgeEl = document.getElementById("alert-badge-type");
        const descEl = document.getElementById("alert-desc-text");
        const medCard = document.getElementById("card-medical-dispatch");
        const navRouteBtn = document.getElementById("btn-nav-route");
        const evidenceImg = document.getElementById("alert-evidence-img");

        if (alertBox) alertBox.className = "alert-box standby";
        if (badgeEl) {
            badgeEl.textContent = "SAFE MONITORING";
            badgeEl.className = "badge-threat standby";
        }
        if (descEl) descEl.textContent = "All CCTV Nodes operating in Normal State. No active accidents or threats detected.";
        if (medCard) medCard.style.display = "none";
        if (navRouteBtn) navRouteBtn.style.display = "none";
        if (evidenceImg) evidenceImg.style.display = "none";

        if (STATE.mapMarkers.incident) STATE.mapMarkers.incident.remove();
        if (STATE.mapMarkers.routePolyline) STATE.mapMarkers.routePolyline.remove();
        if (STATE.mapMarkers.ambPolyline) STATE.mapMarkers.ambPolyline.remove();

        document.querySelectorAll(".camera-tab").forEach(t => t.classList.remove("threat-alert"));
        renderMapMarkers();
        updateMetrics();
    }
}

// ============================================================================
// INCIDENT AUDIT FEED
// ============================================================================
function addToIncidentFeed(incident) {
    const list = document.getElementById("incident-feed-list");
    if (!list) return;

    STATE.incidentHistory.unshift(incident);

    const item = document.createElement("div");
    item.className = "feed-item critical";
    item.innerHTML = `
        <div class="feed-top">
            <span>🚨 ${incident.threat_type || "INCIDENT"}</span>
            <span>${new Date().toLocaleTimeString()}</span>
        </div>
        <div class="feed-content">${incident.description || "Incident logged"}</div>
        <small style="color: var(--text-muted);">Cam: ${incident.camera_id} • 🚑 Amb: ${incident.assigned_ambulance || "108"} • 🚓 Police: ${incident.assigned_police || "PCR Alpha"}</small>
    `;

    list.prepend(item);
    if (list.children.length > 20) {
        list.removeChild(list.lastChild);
    }
}

function updateMetrics() {
    const activeThreatsEl = document.getElementById("stat-active-threats");
    const totalCamsEl = document.getElementById("stat-total-cams");
    const activePatrolsEl = document.getElementById("stat-active-patrols");
    const ambCountEl = document.getElementById("stat-ambulances");

    if (activeThreatsEl) activeThreatsEl.textContent = STATE.activeAlert ? "1 ACTIVE" : "0 NORMAL";
    if (totalCamsEl) totalCamsEl.textContent = STATE.cameras.length;
    if (activePatrolsEl) activePatrolsEl.textContent = `${STATE.policeUnits.length} READY`;
    if (ambCountEl) ambCountEl.textContent = `${STATE.ambulances.length} READY`;
}

// ============================================================================
// DEMO SIMULATION GENERATOR
// ============================================================================
async function triggerSimulation(threatType) {
    const descriptions = {
        "ROAD_ACCIDENT": "Severe Road Traffic Accident / Collision with pedestrian/motorcyclist down on road",
        "FALL_COLLAPSE": "Individual collapsed / lying motionless on ground level (Emergency CPR required)",
        "ASSAULT_STRIKE": "Aggressive physical strike / assault altercation detected by AI Pose Analysis",
        "KIDNAP_DRAGGING": "Suspected abduction / victim violently dragged across public corridor",
        "DISTRESS_SOS": "Person raised both arms overhead in emergency SOS distress posture"
    };

    const categories = {
        "ROAD_ACCIDENT": "MEDICAL_TRAUMA",
        "FALL_COLLAPSE": "MEDICAL_AED",
        "ASSAULT_STRIKE": "POLICE_SECURITY",
        "KIDNAP_DRAGGING": "POLICE_SECURITY",
        "DISTRESS_SOS": "POLICE_SECURITY"
    };

    const cam = STATE.cameras.find(c => c.id === STATE.activeCameraId) || STATE.cameras[0] || {};

    const payload = {
        camera_id: cam.id || "TN_CHE_01",
        threat_type: threatType,
        category: categories[threatType] || "MEDICAL_TRAUMA",
        severity: "CRITICAL",
        description: descriptions[threatType] || "Emergency Incident Detected",
        location: {
            lat: cam.lat || 13.0827,
            lon: cam.lon || 80.2707,
            address: cam.address || "Tamil Nadu Emergency Grid"
        }
    };

    try {
        const res = await fetch("/safety-alert", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });
        const result = await res.json();
        console.log("Emergency Dispatched:", result);
    } catch (e) {
        console.error("Dispatch error:", e);
    }
}

// ============================================================================
// RESOLVE INCIDENT
// ============================================================================
async function resolveCurrentThreat() {
    if (!STATE.activeAlert || !STATE.activeAlert.track_id) {
        alert("No active incident to resolve.");
        return;
    }

    try {
        const res = await fetch("/mark-caught", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ track_id: STATE.activeAlert.track_id })
        });
        const data = await res.json();
        console.log("Resolved:", data);
        onTrackResolved(STATE.activeAlert.track_id);
    } catch (e) {
        console.error("Resolve error:", e);
    }
}

// ============================================================================
// FIR & TRAUMA DOSSIER MODAL
// ============================================================================
function openFIRModal() {
    const modal = document.getElementById("fir-modal");
    const firContent = document.getElementById("fir-report-content");
    if (!modal || !firContent) return;

    const alert = STATE.activeAlert || {
        track_id: "EMG-TN-2026-01",
        threat_type: "ROAD_ACCIDENT",
        severity: "CRITICAL",
        description: "Road traffic accident with motorcycle impact and casualty down",
        camera_id: "TN_CHE_01",
        camera_name: "Chennai Central Main Concourse",
        location: { lat: 13.0827, lon: 80.2707, address: "Chennai Central Station, Chennai, Tamil Nadu" },
        assigned_police: "Chennai Police PCR Patrol Alpha",
        assigned_ambulance: "TN-01-AMB-108",
        ambulance_driver: "M. Selvakumar (+91-98765-10801)",
        reserved_hospital: "Rajiv Gandhi Govt General Hospital",
        nearest_aed: "Platform 1 Emergency AED Kiosk"
    };

    const firNo = `EMG/TN/${new Date().getFullYear()}/${Math.floor(100000 + Math.random() * 900000)}`;

    firContent.innerHTML = `
        <div style="text-align: center; border-bottom: 2px solid var(--border-subtle); padding-bottom: 12px; margin-bottom: 16px;">
            <h2 style="font-family: var(--font-tech); font-size: 22px; color: var(--accent-cyan); letter-spacing: 1px;">
                GOVERNMENT OF TAMIL NADU • STATE EMERGENCY DISPATCH
            </h2>
            <h4 style="font-size: 13px; color: var(--text-muted); text-transform: uppercase;">
                Integrated Medical Trauma & Police First Information Report (FIR)
            </h4>
        </div>

        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px; font-size: 13px; margin-bottom: 16px;">
            <div><strong>Case Reference:</strong> <span style="color: var(--accent-cyan); font-family: var(--font-mono);">${firNo}</span></div>
            <div><strong>Timestamp:</strong> <span>${new Date().toLocaleString()}</span></div>
            <div><strong>Incident Class:</strong> <span style="color: #ff3355; font-weight: 700;">${alert.threat_type}</span></div>
            <div><strong>Detection AI:</strong> <span>Mirai Dual YOLOv8 Detection + Pose + ANPR</span></div>
            <div><strong>Surveillance Node:</strong> <span>${alert.camera_id} (${alert.camera_name || ""})</span></div>
            <div><strong>GPS Coordinates:</strong> <span style="font-family: var(--font-mono);">${alert.location?.lat}, ${alert.location?.lon}</span></div>
            <div style="grid-column: span 2;"><strong>Location Address:</strong> <span>${alert.location?.address || "Tamil Nadu"}</span></div>
        </div>

        <div style="background: rgba(0, 242, 254, 0.08); border-left: 3px solid #00f2fe; padding: 10px 14px; border-radius: var(--radius-sm); margin-bottom: 12px;">
            <strong style="color: #00f2fe; font-size: 12px;">🏷️ ANPR VEHICLE REGISTRATION & DAMAGE ASSESSMENT:</strong>
            <div style="font-size: 13px; margin-top: 4px;">
                • Registered License Plate: <strong style="color: #00f2fe; font-family: var(--font-mono);">${alert.license_plate || "TN-01-BK-4921"}</strong><br>
                • Identified Vehicle Type: <strong>${alert.vehicle_type || "MOTORCYCLE / TWO-WHEELER"}</strong><br>
                • Impact Coordinates: <strong>Primary Collision Contact Zone Confirmed</strong>
            </div>
        </div>

        <div style="background: rgba(255, 183, 3, 0.08); border-left: 3px solid #ffb703; padding: 10px 14px; border-radius: var(--radius-sm); margin-bottom: 12px;">
            <strong style="color: #ffb703; font-size: 12px;">🚑 MEDICAL DISPATCH DISPOSITION:</strong>
            <div style="font-size: 13px; margin-top: 4px;">
                • Dispatched Ambulance: <strong>${alert.assigned_ambulance}</strong> (${alert.ambulance_driver || "108 Unit"})<br>
                • Reserved Hospital ICU Bed: <strong>${alert.reserved_hospital}</strong><br>
                • Defibrillator Located: <strong>${alert.nearest_aed}</strong>
            </div>
        </div>

        <div style="background: rgba(0, 242, 254, 0.08); border-left: 3px solid var(--accent-cyan); padding: 10px 14px; border-radius: var(--radius-sm); margin-bottom: 16px;">
            <strong style="color: var(--accent-cyan); font-size: 12px;">🚓 LAW ENFORCEMENT DISPOSITION:</strong>
            <div style="font-size: 13px; margin-top: 4px;">
                • Assigned Police Flying Squad: <strong>${alert.assigned_police}</strong><br>
                • GPS Live Route Dispatched: Confirmed
            </div>
        </div>

        <div style="display: flex; justify-content: flex-end; gap: 10px;">
            <button onclick="window.print()" class="btn-tactical" style="background: var(--accent-cyan); color: #000; font-weight: 700;">
                🖨️ Print / Export PDF
            </button>
            <button onclick="closeFIRModal()" class="btn-tactical">
                Close
            </button>
        </div>
    `;

    modal.classList.add("open");
}

function closeFIRModal() {
    const modal = document.getElementById("fir-modal");
    if (modal) modal.classList.remove("open");
}

function setupEventListeners() {
    const soundBtn = document.getElementById("btn-sound-toggle");
    if (soundBtn) {
        soundBtn.onclick = () => {
            STATE.soundEnabled = !STATE.soundEnabled;
            soundBtn.textContent = STATE.soundEnabled ? "🔊 ALARMS ON" : "🔇 MUTED";
            soundBtn.classList.toggle("active", STATE.soundEnabled);
        };
    }
}

async function handleVideoUpload(event) {
    const file = event.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append("file", file);

    const hudName = document.getElementById("hud-cam-name");
    if (hudName) hudName.textContent = `Uploading ${file.name}...`;

    try {
        const res = await fetch("/api/upload-video", {
            method: "POST",
            body: formData
        });
        const data = await res.json();
        console.log("Upload response:", data);

        if (data.status === "UPLOAD_SUCCESS") {
            const streamImg = document.getElementById("main-video-stream");
            if (streamImg) {
                streamImg.src = `/camera/live?video=${encodeURIComponent(data.filename)}&t=${Date.now()}`;
            }
            if (hudName) {
                hudName.textContent = `📁 File Stream: ${data.filename} (YOLOv8 AI Inference Active)`;
            }
        }
    } catch (e) {
        console.error("Upload error:", e);
        alert("Failed to upload video file: " + e.message);
    }
}

