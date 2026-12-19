/* ==========================================================================
   AgriSmart Frontend Redesign — Interactive Preview Controller
   --------------------------------------------------------------------------
   INTEGRATION POINTS (Not connected — Preview Only):
   - Auth / Profile    -> POST /login, /register
   - Disease Detection -> POST /predict-disease
   - Weather           -> GET  /weather?location=...
   - Nearby Markets    -> GET  /market?lat=...&lon=...&radius=...
   - Crop Prices       -> GET  /prices?crop=...&state=...
   - Soil Guide        -> GET  /soil?type=...
   - Farmer Calendar   -> GET  /calendar?state=...&season=...
   - Govt. Schemes     -> GET  /schemes
   - AI Chatbot        -> POST /farmer-ai
   - Language          -> POST /set-language
   ========================================================================== */

import {
  UI_STRINGS,
  DISEASE_SAMPLES,
  SCHEMES_DATA,
  MARKET_SAMPLES,
  CROP_PRICES,
  WEATHER_SAMPLES,
  SOIL_PROFILES,
  FARMER_CALENDAR,
  CHATBOT_TOPICS
} from "./data/sampleData.js";

function loadJson(key, fallback) {
  try {
    const raw = localStorage.getItem(key);
    return raw ? JSON.parse(raw) : fallback;
  } catch {
    return fallback;
  }
}

function saveJson(key, value) {
  try {
    localStorage.setItem(key, JSON.stringify(value));
  } catch {
    /* ignore storage quota errors in preview */
  }
}

const state = {
  route: "home",
  lang: "en",
  cameraStream: null,
  largeText: loadJson("agrismart_large_text", false),
  profile: loadJson("agrismart_profile", null),
  saved: loadJson("agrismart_saved", { schemes: [], prices: [], soils: [] }),
  calTasks: loadJson("agrismart_cal_tasks", {}),
  priceUnit: "qtl",
  chatHistory: [
    {
      sender: "bot",
      text: "Namaste! I am AgriSmart AI (Preview). Ask me about crop diseases, irrigation, mandi prices, weather, soil health, or government schemes."
    }
  ]
};

const mainContent = document.getElementById("main-content");
const headerTitle = document.getElementById("header-page-title");
const languageSelect = document.getElementById("language-select");
const sidebar = document.getElementById("sidebar");
const sidebarBackdrop = document.getElementById("sidebar-backdrop");
const openSidebarBtn = document.getElementById("open-sidebar");
const closeSidebarBtn = document.getElementById("close-sidebar");
const textSizeToggle = document.getElementById("text-size-toggle");
const openProfileBtn = document.getElementById("open-profile-btn");
const closeProfileBtn = document.getElementById("close-profile-btn");
const profileModal = document.getElementById("profile-modal");
const profileForm = document.getElementById("profile-form");
const resetProfileBtn = document.getElementById("reset-profile-btn");
const profileBtnLabel = document.getElementById("profile-btn-label");
const toastEl = document.getElementById("toast");

let toastTimer = null;

function showToast(message) {
  toastEl.textContent = message;
  toastEl.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    toastEl.hidden = true;
  }, 3000);
}

function stopCamera() {
  if (state.cameraStream) {
    state.cameraStream.getTracks().forEach(track => track.stop());
    state.cameraStream = null;
  }
}

function stopSpeaking() {
  if ("speechSynthesis" in window) {
    window.speechSynthesis.cancel();
  }
}

function speakText(text, btnEl) {
  if (!("speechSynthesis" in window)) {
    showToast("Read-aloud is not supported in this browser.");
    return;
  }
  if (window.speechSynthesis.speaking) {
    window.speechSynthesis.cancel();
    if (btnEl) btnEl.textContent = `🔊 ${t("btnListen")}`;
    return;
  }
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.rate = 0.96;
  utterance.onend = () => {
    if (btnEl) btnEl.textContent = `🔊 ${t("btnListen")}`;
  };
  if (btnEl) btnEl.textContent = `⏹ ${t("btnStop")}`;
  window.speechSynthesis.speak(utterance);
}

function startVoiceInput(inputEl, micBtn, onResult) {
  const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!Recognition) {
    showToast("Voice input is not supported in this browser. Please type instead.");
    return;
  }
  const rec = new Recognition();
  rec.lang = state.lang === "en" ? "en-IN" : `${state.lang}-IN`;
  rec.interimResults = false;
  micBtn.setAttribute("aria-pressed", "true");
  rec.onresult = e => {
    const transcript = e.results[0]?.[0]?.transcript || "";
    inputEl.value = transcript;
    micBtn.setAttribute("aria-pressed", "false");
    if (onResult) onResult(transcript);
  };
  rec.onerror = () => {
    micBtn.setAttribute("aria-pressed", "false");
    showToast("Could not capture voice. Please try typing.");
  };
  rec.onend = () => micBtn.setAttribute("aria-pressed", "false");
  rec.start();
}

function t(key) {
  const dict = UI_STRINGS[state.lang] || UI_STRINGS.en;
  return dict[key] ?? UI_STRINGS.en[key] ?? key;
}

function applyTranslations() {
  document.documentElement.lang = state.lang;
  document.querySelectorAll("[data-i18n]").forEach(el => {
    const key = el.getAttribute("data-i18n");
    const value = t(key);
    if (key === "previewBanner") {
      el.innerHTML = value;
    } else {
      el.textContent = value;
    }
  });
  updateProfileButton();
}

function updateProfileButton() {
  profileBtnLabel.textContent = state.profile?.name
    ? state.profile.name
    : t("farmerProfileBtn");
}

function applyTextSize() {
  document.body.classList.toggle("large-text", state.largeText);
  textSizeToggle.setAttribute("aria-pressed", String(state.largeText));
}

function toggleSaved(bucket, id, label) {
  const list = state.saved[bucket] || [];
  const exists = list.includes(id);
  state.saved[bucket] = exists ? list.filter(item => item !== id) : [...list, id];
  saveJson("agrismart_saved", state.saved);
  showToast(exists ? `Removed "${label}" from Saved` : `Saved "${label}" to Home`);
  return !exists;
}

function closeMobileSidebar() {
  sidebar.classList.remove("open");
  sidebarBackdrop.hidden = true;
  openSidebarBtn.setAttribute("aria-expanded", "false");
}

function openMobileSidebar() {
  sidebar.classList.add("open");
  sidebarBackdrop.hidden = false;
  openSidebarBtn.setAttribute("aria-expanded", "true");
}

function setActiveNav(route) {
  document.querySelectorAll("#primary-nav .nav-item").forEach(link => {
    const isActive = link.dataset.route === route;
    link.classList.toggle("active", isActive);
    if (isActive) {
      link.setAttribute("aria-current", "page");
      headerTitle.textContent = link.textContent.trim();
    } else {
      link.removeAttribute("aria-current");
    }
  });

  document.querySelectorAll("#mobile-bottom-nav .bottom-nav-item").forEach(link => {
    link.classList.toggle("active", link.dataset.route === route);
  });
}

function navigate(route) {
  const validRoutes = new Set([
    "home", "disease", "weather", "soil", "calendar",
    "markets", "prices", "schemes", "assistant"
  ]);
  const target = validRoutes.has(route) ? route : "home";
  if (state.route === "disease" && target !== "disease") {
    stopCamera();
  }
  stopSpeaking();
  state.route = target;
  window.location.hash = `#${target}`;
  setActiveNav(target);
  closeMobileSidebar();
  renderCurrentRoute();
  mainContent.focus();
}

function renderLoadingState(label = "Loading sample preview...") {
  return `
    <div class="state-box" role="status" aria-live="polite">
      <div class="spinner" aria-hidden="true"></div>
      <h3>Please wait</h3>
      <p>${label}</p>
    </div>
  `;
}

function renderEmptyState(title, message, actionHtml = "") {
  return `
    <div class="state-box" role="status">
      <div style="font-size:2rem" aria-hidden="true">🌾</div>
      <h3>${title}</h3>
      <p>${message}</p>
      ${actionHtml}
    </div>
  `;
}

function renderErrorState(title, message, retryId = "retry-btn") {
  return `
    <div class="state-box state-error" role="alert">
      <div style="font-size:2rem" aria-hidden="true">⚠️</div>
      <h3>${title}</h3>
      <p>${message}</p>
      <button type="button" class="btn btn-secondary btn-sm" id="${retryId}">Try again</button>
    </div>
  `;
}

function makeSampleLeafSvg(sampleKey) {
  const spotColor = sampleKey === "healthy" ? "#4ade80" : sampleKey === "rice_blast" ? "#b45309" : "#92400e";
  const spots = sampleKey === "healthy"
    ? ""
    : `<circle cx="95" cy="65" r="7" fill="${spotColor}"/><circle cx="122" cy="88" r="9" fill="${spotColor}"/><circle cx="88" cy="105" r="6" fill="${spotColor}"/>`;
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 220 150"><rect width="220" height="150" rx="14" fill="#eef6ef"/><path d="M110 20 C160 38 175 88 110 132 C45 88 60 38 110 20 Z" fill="#2f855a"/><path d="M110 25 L110 130" stroke="#bbf7d0" stroke-width="3"/>${spots}</svg>`;
  return `data:image/svg+xml;utf8,${encodeURIComponent(svg)}`;
}

/* ==========================================================================
   1. HOME / DASHBOARD VIEW
   ========================================================================== */
function renderHome() {
  const profileGreeting = state.profile?.name
    ? `Welcome back, ${state.profile.name} (${state.profile.town}, ${state.profile.state})`
    : t("heroKicker");

  const defaultCity = state.profile?.town && WEATHER_SAMPLES[state.profile.town]
    ? state.profile.town
    : "Warangal";
  const w = WEATHER_SAMPLES[defaultCity];

  const savedItems = [
    ...state.saved.schemes.map(id => {
      const s = SCHEMES_DATA.find(x => x.id === id);
      return s ? { route: "schemes", icon: "🏛️", title: s.name, sub: s.stateLabel } : null;
    }),
    ...state.saved.prices.map(id => {
      const p = CROP_PRICES.find(x => x.id === id);
      return p ? { route: "prices", icon: "📈", title: `${p.commodity} (${p.market})`, sub: `₹${p.modal}/qtl` } : null;
    }),
    ...state.saved.soils.map(name => {
      const s = SOIL_PROFILES.find(x => x.name === name);
      return s ? { route: "soil", icon: "🌱", title: s.name, sub: s.category } : null;
    })
  ].filter(Boolean);

  const features = [
    { route: "disease", icon: "🌿", title: t("navDisease"), desc: "Upload or capture a leaf photo to preview disease detection and practical field remedies." },
    { route: "weather", icon: "🌦️", title: t("navWeather"), desc: "Check current conditions, 5-day rain outlook, and spray/irrigation timing by town or district." },
    { route: "markets", icon: "📍", title: t("navMarkets"), desc: "Find nearby mandis and direct farmer markets within a selectable 5–50 km radius." },
    { route: "prices", icon: "📈", title: t("navPrices"), desc: "Compare commodity modal prices (₹/quintal and ₹/kg) across states and report dates." },
    { route: "soil", icon: "🌱", title: t("navSoil"), desc: "Explore soil textures and Indian soil groups with water, nutrient, and crop guidance." },
    { route: "calendar", icon: "🗓️", title: t("navCalendar"), desc: "Track Kharif and Rabi crop stages with month-by-month field task checklists." },
    { route: "schemes", icon: "🏛️", title: t("navSchemes"), desc: "Browse Central and State farmer support programmes with eligibility and official portals." },
    { route: "assistant", icon: "🤖", title: t("navAssistant"), desc: "Chat with the AI farming assistant for quick answers on pests, water, prices, and schemes.", highlight: true }
  ];

  mainContent.innerHTML = `
    <section class="hero-card" aria-labelledby="hero-heading">
      <div>
        <p class="page-kicker" style="color:#a7f3d0">${profileGreeting}</p>
        <h1 id="hero-heading">${t("heroTitle")}</h1>
        <p>${t("heroDesc")}</p>
        <div class="hero-actions">
          <a href="#disease" data-route="disease" class="btn btn-amber">${t("heroPrimaryBtn")}</a>
          <a href="#assistant" data-route="assistant" class="btn btn-ghost-light">${t("heroSecondaryBtn")}</a>
        </div>
      </div>
      <div class="hero-summary" aria-label="Sample farm snapshot">
        <div class="mini-stat">
          <div>
            <span>Sample Weather · ${defaultCity}</span>
            <strong>${w.tempC}°C · ${w.condition}</strong>
          </div>
          <span aria-hidden="true" style="font-size:1.6rem">⛅</span>
        </div>
        <div class="mini-stat">
          <div>
            <span>Current Season Stage (Rabi)</span>
            <strong>Vegetative &amp; Irrigation</strong>
          </div>
          <span aria-hidden="true" style="font-size:1.6rem">🗓️</span>
        </div>
        <div class="mini-stat">
          <div>
            <span>Sample Mandi · ${state.profile?.crop || "Paddy (Sona)"}</span>
            <strong>₹2,450 / quintal</strong>
          </div>
          <span aria-hidden="true" style="font-size:1.6rem">📈</span>
        </div>
      </div>
    </section>

    ${savedItems.length ? `
      <section style="margin-bottom:28px" aria-labelledby="saved-heading">
        <div class="page-header" style="margin-bottom:14px">
          <div>
            <p class="page-kicker">Your Bookmarks</p>
            <h2 id="saved-heading" style="margin:0;font-size:1.25rem">Saved for Quick Access</h2>
          </div>
        </div>
        <div class="grid-3">
          ${savedItems.map(item => `
            <a href="#${item.route}" data-route="${item.route}" class="card" style="text-decoration:none;display:flex;align-items:center;gap:12px;padding:16px">
              <span style="font-size:1.5rem" aria-hidden="true">${item.icon}</span>
              <div>
                <strong style="display:block">${item.title}</strong>
                <small style="color:var(--text-muted)">${item.sub}</small>
              </div>
            </a>
          `).join("")}
        </div>
      </section>
    ` : ""}

    <section aria-labelledby="all-tools-heading">
      <div class="page-header">
        <div>
          <p class="page-kicker">All Capabilities</p>
          <h2 id="all-tools-heading" style="margin:0;font-size:1.4rem">Choose a tool to preview</h2>
        </div>
        <span class="badge badge-amber">Preview Mode · Sample Data</span>
      </div>

      <div class="feature-grid">
        ${features.map(f => `
          <article class="feature-card ${f.highlight ? "is-highlighted" : ""}">
            <div class="feature-icon" aria-hidden="true">${f.icon}</div>
            <h2>${f.title}</h2>
            <p>${f.desc}</p>
            <a href="#${f.route}" data-route="${f.route}" class="btn ${f.highlight ? "btn-primary" : "btn-secondary"} btn-sm">
              Open ${f.title} →
            </a>
          </article>
        `).join("")}
      </div>
    </section>
  `;
}

/* ==========================================================================
   2. CROP DISEASE DETECTION VIEW
   ========================================================================== */
function renderDisease() {
  mainContent.innerHTML = `
    <header class="page-header">
      <div>
        <p class="page-kicker">Crop Health</p>
        <h1>🌿 ${t("navDisease")}</h1>
        <p>Upload a leaf photo, use your device camera, or pick a sample leaf below to preview the diagnostic result layout.</p>
      </div>
      <div class="state-toolbar">
        <button type="button" class="btn btn-secondary btn-sm" id="demo-disease-error">Preview Error State</button>
      </div>
    </header>

    <div class="grid-2">
      <section class="card" aria-labelledby="upload-heading">
        <h2 id="upload-heading" style="margin-top:0">1. Provide a Leaf Photo</h2>
        <div class="upload-zone" id="drop-zone">
          <p style="margin:0 0 12px;font-weight:600">Drag &amp; drop a leaf image here, or choose an option:</p>
          <div class="upload-actions">
            <label class="btn btn-primary btn-sm" for="leaf-file-input" style="cursor:pointer">
              📁 Upload Photo
            </label>
            <input id="leaf-file-input" type="file" accept="image/*" class="sr-only">
            <button type="button" class="btn btn-secondary btn-sm" id="start-camera-btn">📷 Use Camera</button>
          </div>
          <video id="camera-video" class="preview-media" autoplay playsinline hidden></video>
          <div id="camera-controls" hidden style="margin-top:10px;display:flex;gap:8px;justify-content:center">
            <button type="button" class="btn btn-amber btn-sm" id="capture-photo-btn">Capture Leaf</button>
            <button type="button" class="btn btn-secondary btn-sm" id="stop-camera-btn">Cancel</button>
          </div>
          <img id="leaf-preview-img" class="preview-media" alt="Selected leaf preview" hidden>
        </div>

        <div style="margin-top:18px">
          <p style="margin:0 0 8px;font-weight:700;font-size:0.9rem">Or test instantly with a sample leaf:</p>
          <div class="chip-row">
            ${Object.entries(DISEASE_SAMPLES).map(([key, item]) => `
              <button type="button" class="chip sample-leaf-btn" data-sample="${key}">${item.label}</button>
            `).join("")}
          </div>
        </div>
      </section>

      <section class="card" aria-labelledby="result-heading">
        <h2 id="result-heading" style="margin-top:0">2. Detection Result (Sample)</h2>
        <div id="disease-result-area">
          ${renderEmptyState(
            "No leaf selected yet",
            "Upload a photo, capture from camera, or click one of the sample leaf chips to preview a diagnosis."
          )}
        </div>
      </section>
    </div>

    <p class="advisory-note"><strong>Preview Notice:</strong> No image is uploaded to any server. In production, this view connects to the trained plant disease model (<code>/predict-disease</code>). Always confirm with your local agriculture extension officer before applying pesticides.</p>
  `;

  const fileInput = document.getElementById("leaf-file-input");
  const dropZone = document.getElementById("drop-zone");
  const previewImg = document.getElementById("leaf-preview-img");
  const resultArea = document.getElementById("disease-result-area");
  const startCamBtn = document.getElementById("start-camera-btn");
  const cameraVideo = document.getElementById("camera-video");
  const cameraControls = document.getElementById("camera-controls");
  const captureBtn = document.getElementById("capture-photo-btn");
  const stopCamBtn = document.getElementById("stop-camera-btn");

  function runSimulatedAnalysis(sampleKey, customFileName = null) {
    resultArea.innerHTML = renderLoadingState("Analyzing leaf texture and spot patterns (preview)...");
    setTimeout(() => {
      const sample = DISEASE_SAMPLES[sampleKey] || DISEASE_SAMPLES.early_blight;
      const speechSummary = `${sample.crop}. ${sample.condition}. ${sample.symptoms}. Recommended actions: ${sample.treatment.join(" ")}`;
      resultArea.innerHTML = `
        <div class="card result-panel" style="padding:18px;box-shadow:none">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap">
            <span class="badge">${sample.crop}</span>
            <span class="badge badge-amber">Confidence: ${sample.confidence}</span>
          </div>
          <h3 style="margin:12px 0 6px;font-size:1.25rem">${sample.condition}</h3>
          ${customFileName ? `<p style="font-size:0.84rem;color:var(--text-muted);margin:0 0 10px">Selected file: ${customFileName}</p>` : ""}
          <p style="margin:0 0 12px"><strong>Observed signs:</strong> ${sample.symptoms}</p>
          <p style="margin:0 0 6px"><strong>Recommended actions:</strong></p>
          <ul style="margin:0 0 12px;padding-left:20px">
            ${sample.treatment.map(step => `<li>${step}</li>`).join("")}
          </ul>
          <p style="margin:0 0 14px;font-size:0.9rem;color:var(--text-secondary)"><strong>Prevention:</strong> ${sample.prevention}</p>
          <div style="display:flex;flex-wrap:wrap;gap:8px">
            <button type="button" class="btn btn-secondary btn-sm listen-btn" id="listen-disease-btn">🔊 ${t("btnListen")}</button>
            <button type="button" class="btn btn-secondary btn-sm" id="print-disease-btn">🖨️ ${t("btnPrint")}</button>
          </div>
        </div>
      `;
      const listenBtn = document.getElementById("listen-disease-btn");
      listenBtn.addEventListener("click", () => speakText(speechSummary, listenBtn));
      document.getElementById("print-disease-btn").addEventListener("click", () => window.print());
    }, 550);
  }

  function handleFile(file) {
    if (!file || !file.type.startsWith("image/")) {
      resultArea.innerHTML = renderErrorState(
        "Unsupported file",
        "Please select a valid JPG, PNG, or WebP leaf image."
      );
      return;
    }
    stopCamera();
    cameraVideo.hidden = true;
    cameraControls.hidden = true;
    const reader = new FileReader();
    reader.onload = e => {
      previewImg.src = e.target.result;
      previewImg.hidden = false;
      runSimulatedAnalysis("early_blight", file.name);
    };
    reader.readAsDataURL(file);
  }

  fileInput.addEventListener("change", e => handleFile(e.target.files[0]));

  dropZone.addEventListener("dragover", e => {
    e.preventDefault();
    dropZone.classList.add("drag-over");
  });
  dropZone.addEventListener("dragleave", () => dropZone.classList.remove("drag-over"));
  dropZone.addEventListener("drop", e => {
    e.preventDefault();
    dropZone.classList.remove("drag-over");
    handleFile(e.dataTransfer.files[0]);
  });

  document.querySelectorAll(".sample-leaf-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      previewImg.src = makeSampleLeafSvg(btn.dataset.sample);
      previewImg.hidden = false;
      runSimulatedAnalysis(btn.dataset.sample);
    });
  });

  startCamBtn.addEventListener("click", async () => {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      resultArea.innerHTML = renderErrorState(
        "Camera not available",
        "This browser or context does not support live camera access. You can still upload a photo or use a sample leaf."
      );
      return;
    }
    try {
      state.cameraStream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" } });
      cameraVideo.srcObject = state.cameraStream;
      cameraVideo.hidden = false;
      cameraControls.hidden = false;
      previewImg.hidden = true;
    } catch {
      resultArea.innerHTML = renderErrorState(
        "Camera permission denied",
        "Allow camera permission in your browser to capture a leaf photo, or upload an image file instead."
      );
    }
  });

  captureBtn.addEventListener("click", () => {
    const canvas = document.createElement("canvas");
    canvas.width = cameraVideo.videoWidth || 640;
    canvas.height = cameraVideo.videoHeight || 480;
    canvas.getContext("2d").drawImage(cameraVideo, 0, 0, canvas.width, canvas.height);
    previewImg.src = canvas.toDataURL("image/jpeg");
    previewImg.hidden = false;
    cameraVideo.hidden = true;
    cameraControls.hidden = true;
    stopCamera();
    runSimulatedAnalysis("rice_blast", "Camera capture");
  });

  stopCamBtn.addEventListener("click", () => {
    stopCamera();
    cameraVideo.hidden = true;
    cameraControls.hidden = true;
  });

  document.getElementById("demo-disease-error").addEventListener("click", () => {
    resultArea.innerHTML = renderErrorState(
      "Could not analyze image (Demo Error)",
      "The leaf image was too blurry or dark. Please take a clear photo in daylight with one leaf centered.",
      "retry-disease-btn"
    );
    document.getElementById("retry-disease-btn")?.addEventListener("click", () => renderDisease());
  });
}

/* ==========================================================================
   3. WEATHER FORECAST VIEW
   ========================================================================== */
function renderWeather() {
  const cities = Object.keys(WEATHER_SAMPLES);
  const initialCity = state.profile?.town && WEATHER_SAMPLES[state.profile.town]
    ? state.profile.town
    : "Warangal";

  mainContent.innerHTML = `
    <header class="page-header">
      <div>
        <p class="page-kicker">Local Forecast</p>
        <h1>🌦️ ${t("navWeather")}</h1>
        <p>Check current weather and a 5-day farm outlook for your village, town, or district.</p>
      </div>
    </header>

    <form class="controls-bar" id="weather-form">
      <div class="field">
        <label for="weather-location-input">Village, town, or district</label>
        <input id="weather-location-input" class="input" type="text" value="${initialCity}" placeholder="e.g. Warangal, Guntur, Mysuru">
      </div>
      <button type="button" class="btn btn-secondary mic-btn" id="weather-mic-btn" aria-pressed="false" title="Speak town name">🎤</button>
      <button type="submit" class="btn btn-primary">Check Weather</button>
      <button type="button" class="btn btn-secondary" id="weather-error-demo">Simulate Error</button>
    </form>

    <div class="chip-row" aria-label="Quick sample locations">
      ${cities.map(city => `<button type="button" class="chip weather-chip" data-city="${city}">${city}</button>`).join("")}
    </div>

    <div id="weather-output"></div>
  `;

  const output = document.getElementById("weather-output");
  const input = document.getElementById("weather-location-input");
  const micBtn = document.getElementById("weather-mic-btn");

  function loadWeather(query) {
    output.innerHTML = renderLoadingState(`Fetching sample forecast for "${query}"...`);
    setTimeout(() => {
      const matchKey = Object.keys(WEATHER_SAMPLES).find(k => k.toLowerCase() === query.trim().toLowerCase());
      if (!matchKey) {
        output.innerHTML = renderEmptyState(
          `No sample weather for "${query}"`,
          "In preview mode, sample forecasts are available for Warangal, Guntur, and Mysuru.",
          `<button type="button" class="btn btn-primary btn-sm" id="reset-weather-btn">Show Warangal Sample</button>`
        );
        document.getElementById("reset-weather-btn")?.addEventListener("click", () => {
          input.value = "Warangal";
          loadWeather("Warangal");
        });
        return;
      }

      const w = WEATHER_SAMPLES[matchKey];
      output.innerHTML = `
        <div class="weather-hero">
          <div>
            <span class="badge" style="background:rgba(255,255,255,0.2);color:#fff">Sample Forecast</span>
            <h2 style="margin:10px 0 4px;font-size:1.6rem">${w.location}</h2>
            <p style="margin:0;color:#d8f0e0">${w.condition} · Humidity ${w.humidity} · Wind ${w.wind} · Rain chance ${w.rainChance}</p>
          </div>
          <div class="weather-temp">${w.tempC}°C</div>
        </div>

        <div class="card" style="margin-bottom:18px;border-left:5px solid var(--accent-amber);display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap">
          <div>
            <h3 style="margin:0 0 6px">Field Work Advisory</h3>
            <p style="margin:0;color:var(--text-secondary)">${w.advisory}</p>
          </div>
          <button type="button" class="btn btn-secondary btn-sm listen-btn" id="listen-weather-btn">🔊 ${t("btnListen")}</button>
        </div>

        <div class="forecast-grid">
          ${w.forecast.map(d => `
            <div class="forecast-day">
              <strong>${d.day}</strong>
              <div style="font-size:2rem;margin:8px 0" aria-hidden="true">${d.icon}</div>
              <div><strong>${d.high}</strong> / ${d.low}</div>
              <small style="color:var(--text-muted)">Rain: ${d.rain}</small>
            </div>
          `).join("")}
        </div>
      `;
      const listenBtn = document.getElementById("listen-weather-btn");
      listenBtn.addEventListener("click", () => speakText(`${w.location}. ${w.tempC} degrees Celsius, ${w.condition}. ${w.advisory}`, listenBtn));
    }, 300);
  }

  document.getElementById("weather-form").addEventListener("submit", e => {
    e.preventDefault();
    loadWeather(input.value);
  });

  micBtn.addEventListener("click", () => startVoiceInput(input, micBtn, loadWeather));

  document.querySelectorAll(".weather-chip").forEach(chip => {
    chip.addEventListener("click", () => {
      input.value = chip.dataset.city;
      loadWeather(chip.dataset.city);
    });
  });

  document.getElementById("weather-error-demo").addEventListener("click", () => {
    output.innerHTML = renderErrorState(
      "Weather service unreachable (Demo)",
      "Could not reach the weather provider. Please check your connection and try again.",
      "retry-weather-btn"
    );
    document.getElementById("retry-weather-btn")?.addEventListener("click", () => loadWeather(initialCity));
  });

  loadWeather(initialCity);
}

/* ==========================================================================
   4. NEARBY MARKETS VIEW
   ========================================================================== */
function renderMarkets() {
  mainContent.innerHTML = `
    <header class="page-header">
      <div>
        <p class="page-kicker">Local Market Finder</p>
        <h1>📍 ${t("navMarkets")}</h1>
        <p>Select a search radius and use your location to preview nearby mandis and farmer markets sorted by distance.</p>
      </div>
    </header>

    <div class="controls-bar">
      <div class="field" style="max-width:220px">
        <label for="radius-select">Search radius</label>
        <select id="radius-select" class="select">
          <option value="5">5 km</option>
          <option value="10">10 km</option>
          <option value="15" selected>15 km</option>
          <option value="25">25 km</option>
          <option value="50">50 km</option>
          <option value="custom">Custom…</option>
        </select>
      </div>
      <div class="field" id="custom-radius-wrap" hidden style="max-width:170px">
        <label for="custom-radius-input">Custom (km)</label>
        <input id="custom-radius-input" class="input" type="number" min="1" max="100" value="20">
      </div>
      <button type="button" class="btn btn-primary" id="locate-btn">📍 Use My Location (Preview)</button>
      <button type="button" class="btn btn-secondary" id="market-error-btn">Simulate Location Error</button>
    </div>

    <div id="markets-output"></div>

    <p class="advisory-note">
      <strong>Note:</strong> Sample markets shown for design preview. Confirm trading days before travelling. Official mandi listings are also available on the
      <a href="https://www.enam.gov.in/web/stakeholders-Involved/farmers" target="_blank" rel="noopener noreferrer">e-NAM Farmer Portal ↗</a>.
    </p>
  `;

  const radiusSelect = document.getElementById("radius-select");
  const customWrap = document.getElementById("custom-radius-wrap");
  const customInput = document.getElementById("custom-radius-input");
  const output = document.getElementById("markets-output");

  function getActiveRadius() {
    if (radiusSelect.value === "custom") {
      return Math.max(1, Math.min(100, Number(customInput.value) || 20));
    }
    return Number(radiusSelect.value);
  }

  function showMarkets() {
    const radius = getActiveRadius();
    output.innerHTML = renderLoadingState(`Finding sample markets within ${radius} km...`);
    setTimeout(() => {
      const filtered = MARKET_SAMPLES.filter(m => m.distanceKm <= radius);
      if (!filtered.length) {
        output.innerHTML = renderEmptyState(
          `No markets within ${radius} km`,
          "Try increasing the search radius to 15 km or 25 km to see nearby mandis.",
          `<button type="button" class="btn btn-primary btn-sm" id="expand-radius-btn">Expand to 25 km</button>`
        );
        document.getElementById("expand-radius-btn")?.addEventListener("click", () => {
          radiusSelect.value = "25";
          customWrap.hidden = true;
          showMarkets();
        });
        return;
      }

      output.innerHTML = `
        <p style="margin:0 0 14px;color:var(--text-secondary)">Showing <strong>${filtered.length}</strong> sample market(s) within <strong>${radius} km</strong> of preview location.</p>
        <div class="grid-2">
          ${filtered.map(m => `
            <article class="card">
              <div style="display:flex;justify-content:space-between;gap:8px;align-items:center;margin-bottom:8px">
                <span class="badge">${m.type}</span>
                <strong style="color:var(--primary)">${m.distanceKm} km away</strong>
              </div>
              <h2 style="margin:0 0 8px;font-size:1.15rem">${m.name}</h2>
              <p style="margin:0 0 6px;font-size:0.9rem"><strong>Major crops:</strong> ${m.crops}</p>
              <p style="margin:0 0 12px;font-size:0.88rem;color:var(--text-muted)"><strong>Hours:</strong> ${m.timing}</p>
              <a class="btn btn-secondary btn-sm" href="https://www.openstreetmap.org/search?query=${encodeURIComponent(m.name)}" target="_blank" rel="noopener noreferrer">View on Map ↗</a>
            </article>
          `).join("")}
        </div>
      `;
    }, 320);
  }

  radiusSelect.addEventListener("change", () => {
    customWrap.hidden = radiusSelect.value !== "custom";
    showMarkets();
  });
  customInput.addEventListener("input", showMarkets);
  document.getElementById("locate-btn").addEventListener("click", showMarkets);
  document.getElementById("market-error-btn").addEventListener("click", () => {
    output.innerHTML = renderErrorState(
      "Location access blocked (Demo)",
      "Please allow location permission in your browser settings to find markets near you.",
      "retry-market-btn"
    );
    document.getElementById("retry-market-btn")?.addEventListener("click", showMarkets);
  });

  showMarkets();
}

/* ==========================================================================
   5. CROP PRICES VIEW (with ₹/qtl ↔ ₹/kg toggle & 7-day trend SVG)
   ========================================================================== */
function renderPrices() {
  const states = [...new Set(CROP_PRICES.map(p => p.state))].sort();
  let selectedId = CROP_PRICES[0].id;

  mainContent.innerHTML = `
    <header class="page-header">
      <div>
        <p class="page-kicker">Mandi Rates (Sample)</p>
        <h1>📈 ${t("navPrices")}</h1>
        <p>Filter wholesale crop prices by commodity and state. Click any row to inspect its 7-day sample price trend.</p>
      </div>
      <div class="state-toolbar">
        <button type="button" class="btn btn-secondary btn-sm" id="unit-toggle-btn">
          Unit: ₹/Quintal (Switch to ₹/kg)
        </button>
      </div>
    </header>

    <div class="controls-bar">
      <div class="field">
        <label for="price-search">Search commodity or market</label>
        <input id="price-search" class="input" type="search" placeholder="e.g. Paddy, Tomato, Cotton...">
      </div>
      <button type="button" class="btn btn-secondary mic-btn" id="price-mic-btn" aria-pressed="false" title="Speak crop name">🎤</button>
      <div class="field" style="max-width:240px">
        <label for="price-state">State / Region</label>
        <select id="price-state" class="select">
          <option value="">All India (Sample)</option>
          ${states.map(s => `<option value="${s}">${s}</option>`).join("")}
        </select>
      </div>
    </div>

    <div id="prices-output"></div>
    <div id="price-trend-output"></div>

    <p class="advisory-note"><strong>Sample Data Disclaimer:</strong> All rates shown are illustrative preview figures, not live Agmarknet data. Always verify current daily rates at your local APMC or e-NAM before selling.</p>
  `;

  const searchInput = document.getElementById("price-search");
  const stateSelect = document.getElementById("price-state");
  const unitBtn = document.getElementById("unit-toggle-btn");
  const micBtn = document.getElementById("price-mic-btn");
  const output = document.getElementById("prices-output");
  const trendOutput = document.getElementById("price-trend-output");

  function formatPrice(qtlVal) {
    if (state.priceUnit === "kg") {
      return `₹${(qtlVal / 100).toFixed(2)}/kg`;
    }
    return `₹${qtlVal.toLocaleString("en-IN")}`;
  }

  function renderTrendPanel(row) {
    if (!row) {
      trendOutput.innerHTML = "";
      return;
    }
    const vals = row.trend;
    const minV = Math.min(...vals) - 40;
    const maxV = Math.max(...vals) + 40;
    const pts = vals.map((v, i) => {
      const x = 30 + i * 65;
      const y = 120 - ((v - minV) / (maxV - minV || 1)) * 90;
      return `${x},${y.toFixed(1)}`;
    }).join(" ");

    trendOutput.innerHTML = `
      <section class="card trend-panel" aria-label="7-day sample price trend">
        <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:10px">
          <div>
            <span class="badge">7-Day Sample Trend</span>
            <h2 style="margin:6px 0 0;font-size:1.2rem">${row.commodity} (${row.variety}) — ${row.market}, ${row.state}</h2>
          </div>
          <strong>Latest Modal: ${formatPrice(row.modal)}</strong>
        </div>
        <svg class="trend-chart" viewBox="0 0 460 140" role="img" aria-label="7-day modal price line chart">
          <polyline fill="none" stroke="#1f6f43" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" points="${pts}" />
          ${vals.map((v, i) => {
            const x = 30 + i * 65;
            const y = 120 - ((v - minV) / (maxV - minV || 1)) * 90;
            return `<circle cx="${x}" cy="${y.toFixed(1)}" r="4.5" fill="#c77718" /><text x="${x}" y="136" text-anchor="middle" font-size="10" fill="#64756a">D-${6 - i}</text>`;
          }).join("")}
        </svg>
      </section>
    `;
  }

  function updateTable() {
    const term = searchInput.value.trim().toLowerCase();
    const st = stateSelect.value;
    const rows = CROP_PRICES.filter(r => {
      const matchState = !st || r.state === st;
      const matchTerm = !term || `${r.commodity} ${r.market} ${r.district} ${r.variety}`.toLowerCase().includes(term);
      return matchState && matchTerm;
    });

    if (!rows.length) {
      output.innerHTML = renderEmptyState(
        "No matching crop prices",
        "Try clearing the search box or selecting 'All India (Sample)'.",
        `<button type="button" class="btn btn-primary btn-sm" id="clear-prices-btn">Reset Filters</button>`
      );
      trendOutput.innerHTML = "";
      document.getElementById("clear-prices-btn")?.addEventListener("click", () => {
        searchInput.value = "";
        stateSelect.value = "";
        updateTable();
      });
      return;
    }

    const unitLabel = state.priceUnit === "kg" ? "₹/kg" : "₹/qtl";
    output.innerHTML = `
      <div class="table-wrap">
        <table class="data-table">
          <thead>
            <tr>
              <th>Commodity</th>
              <th>Variety</th>
              <th>Market / District</th>
              <th>State</th>
              <th>Report Date</th>
              <th>Min–Max (${unitLabel})</th>
              <th>Modal (${unitLabel})</th>
              <th>Save</th>
            </tr>
          </thead>
          <tbody>
            ${rows.map(r => {
              const isSaved = state.saved.prices.includes(r.id);
              return `
                <tr>
                  <td><button type="button" class="link-btn select-price-row" data-id="${r.id}">${r.commodity}</button></td>
                  <td>${r.variety}</td>
                  <td>${r.market}, ${r.district}</td>
                  <td>${r.state}</td>
                  <td>${r.date}</td>
                  <td>${formatPrice(r.min)} – ${formatPrice(r.max)}</td>
                  <td><strong style="color:var(--primary)">${formatPrice(r.modal)}</strong></td>
                  <td>
                    <button type="button" class="bookmark-btn save-price-btn" data-id="${r.id}" data-label="${r.commodity} (${r.market})" aria-pressed="${isSaved}">
                      ${isSaved ? `★ ${t("btnSaved")}` : `☆ ${t("btnSave")}`}
                    </button>
                  </td>
                </tr>
              `;
            }).join("")}
          </tbody>
        </table>
      </div>
    `;

    document.querySelectorAll(".select-price-row").forEach(btn => {
      btn.addEventListener("click", () => {
        selectedId = btn.dataset.id;
        renderTrendPanel(CROP_PRICES.find(p => p.id === selectedId));
      });
    });

    document.querySelectorAll(".save-price-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        const nowSaved = toggleSaved("prices", btn.dataset.id, btn.dataset.label);
        btn.setAttribute("aria-pressed", String(nowSaved));
        btn.textContent = nowSaved ? `★ ${t("btnSaved")}` : `☆ ${t("btnSave")}`;
      });
    });

    renderTrendPanel(rows.find(r => r.id === selectedId) || rows[0]);
  }

  unitBtn.addEventListener("click", () => {
    state.priceUnit = state.priceUnit === "qtl" ? "kg" : "qtl";
    unitBtn.textContent = state.priceUnit === "qtl"
      ? "Unit: ₹/Quintal (Switch to ₹/kg)"
      : "Unit: ₹/kg (Switch to ₹/Quintal)";
    updateTable();
  });

  micBtn.addEventListener("click", () => startVoiceInput(searchInput, micBtn, updateTable));
  searchInput.addEventListener("input", updateTable);
  stateSelect.addEventListener("change", updateTable);
  updateTable();
}

/* ==========================================================================
   6. SOIL GUIDE VIEW
   ========================================================================== */
function renderSoil() {
  mainContent.innerHTML = `
    <header class="page-header">
      <div>
        <p class="page-kicker">Soil Health &amp; Care</p>
        <h1>🌱 ${t("navSoil")}</h1>
        <p>Select a soil type or Indian soil group to view field identification signs, suitable crops, water tips, and nutrient management.</p>
      </div>
    </header>

    <div class="controls-bar">
      <div class="field">
        <label for="soil-select">Choose soil type</label>
        <select id="soil-select" class="select">
          ${SOIL_PROFILES.map((s, idx) => `<option value="${idx}">${s.name} (${s.category})</option>`).join("")}
        </select>
      </div>
    </div>

    <div id="soil-output"></div>
  `;

  const select = document.getElementById("soil-select");
  const output = document.getElementById("soil-output");

  function showSoil() {
    const s = SOIL_PROFILES[Number(select.value)] || SOIL_PROFILES[0];
    const isSaved = state.saved.soils.includes(s.name);
    output.innerHTML = `
      <div class="card" style="margin-bottom:18px;background:linear-gradient(135deg,#f4faf5,#ffffff)">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap">
          <span class="badge">${s.category}</span>
          <div style="display:flex;gap:8px">
            <button type="button" class="btn btn-secondary btn-sm listen-btn" id="listen-soil-btn">🔊 ${t("btnListen")}</button>
            <button type="button" class="bookmark-btn" id="save-soil-btn" aria-pressed="${isSaved}">
              ${isSaved ? `★ ${t("btnSaved")}` : `☆ ${t("btnSave")}`}
            </button>
          </div>
        </div>
        <h2 style="margin:10px 0 8px">${s.name}</h2>
        <p style="margin:0;color:var(--text-secondary)">${s.description}</p>
      </div>

      <div class="grid-2">
        <article class="card"><h3>🔍 Field Identification Signs</h3><p>${s.signs}</p></article>
        <article class="card"><h3>🌾 Best Suited Crops</h3><p>${s.crops}</p></article>
        <article class="card"><h3>✅ Key Advantages</h3><p>${s.advantages}</p></article>
        <article class="card"><h3>⚠️ Limitations to Watch</h3><p>${s.limitations}</p></article>
        <article class="card"><h3>💧 Water Management</h3><p>${s.water}</p></article>
        <article class="card"><h3>🧪 Nutrient &amp; Fertilizer Tips</h3><p>${s.nutrients}</p></article>
        <article class="card"><h3>🚜 Field Practices</h3><p>${s.practices}</p></article>
        <article class="card"><h3>🛡️ Pest &amp; Disease Care</h3><p>${s.pests}</p></article>
      </div>
    `;

    const listenBtn = document.getElementById("listen-soil-btn");
    listenBtn.addEventListener("click", () => speakText(`${s.name}. ${s.description}. Best crops: ${s.crops}. Water management: ${s.water}`, listenBtn));

    const saveBtn = document.getElementById("save-soil-btn");
    saveBtn.addEventListener("click", () => {
      const nowSaved = toggleSaved("soils", s.name, s.name);
      saveBtn.setAttribute("aria-pressed", String(nowSaved));
      saveBtn.textContent = nowSaved ? `★ ${t("btnSaved")}` : `☆ ${t("btnSave")}`;
    });
  }

  select.addEventListener("change", showSoil);
  showSoil();
}

/* ==========================================================================
   7. FARMER CALENDAR VIEW (with Interactive Task Checkboxes)
   ========================================================================== */
function renderCalendar() {
  const states = Object.keys(FARMER_CALENDAR);
  const initialState = state.profile?.state && FARMER_CALENDAR[state.profile.state]
    ? state.profile.state
    : states[0];

  mainContent.innerHTML = `
    <header class="page-header">
      <div>
        <p class="page-kicker">Seasonal Crop Stages</p>
        <h1>🗓️ ${t("navCalendar")}</h1>
        <p>Select your state and cropping season. Tick off field tasks as you complete them (saved in browser preview).</p>
      </div>
    </header>

    <div class="controls-bar">
      <div class="field">
        <label for="cal-state">State</label>
        <select id="cal-state" class="select">
          ${states.map(st => `<option value="${st}" ${st === initialState ? "selected" : ""}>${st}</option>`).join("")}
        </select>
      </div>
      <div class="field">
        <label for="cal-season">Season</label>
        <select id="cal-season" class="select">
          <option value="Rabi" selected>Rabi (Winter)</option>
          <option value="Kharif">Kharif (Monsoon)</option>
        </select>
      </div>
    </div>

    <div id="calendar-output" class="grid-2"></div>
  `;

  const stateEl = document.getElementById("cal-state");
  const seasonEl = document.getElementById("cal-season");
  const output = document.getElementById("calendar-output");

  function showCalendar() {
    const stages = FARMER_CALENDAR[stateEl.value]?.[seasonEl.value] || [];
    if (!stages.length) {
      output.innerHTML = renderEmptyState("No calendar entries", "Select another state or season combination.");
      return;
    }

    output.innerHTML = stages.map((st, sIdx) => {
      const doneCount = st.tasks.filter((_, tIdx) => state.calTasks[`${stateEl.value}-${seasonEl.value}-${sIdx}-${tIdx}`]).length;
      return `
        <article class="card stage-card ${st.status === "Current" ? "is-current" : ""}">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px">
            <span class="badge ${st.status === "Current" ? "badge-amber" : ""}">${st.status}</span>
            <span style="font-size:0.86rem;font-weight:700;color:var(--text-secondary)">${st.months} · ${doneCount}/${st.tasks.length} done</span>
          </div>
          <h2 style="margin:0 0 12px;font-size:1.15rem">${st.stage}</h2>
          <ul class="task-list">
            ${st.tasks.map((task, tIdx) => {
              const key = `${stateEl.value}-${seasonEl.value}-${sIdx}-${tIdx}`;
              const checked = Boolean(state.calTasks[key]);
              return `
                <li class="task-item">
                  <label>
                    <input type="checkbox" class="cal-task-cb" data-key="${key}" ${checked ? "checked" : ""}>
                    <span>${task}</span>
                  </label>
                </li>
              `;
            }).join("")}
          </ul>
        </article>
      `;
    }).join("");

    document.querySelectorAll(".cal-task-cb").forEach(cb => {
      cb.addEventListener("change", () => {
        state.calTasks[cb.dataset.key] = cb.checked;
        saveJson("agrismart_cal_tasks", state.calTasks);
        showCalendar();
      });
    });
  }

  stateEl.addEventListener("change", showCalendar);
  seasonEl.addEventListener("change", showCalendar);
  showCalendar();
}

/* ==========================================================================
   8. GOVERNMENT SCHEMES VIEW (with Bookmarks)
   ========================================================================== */
function renderSchemes() {
  mainContent.innerHTML = `
    <header class="page-header">
      <div>
        <p class="page-kicker">Farmer Support · India</p>
        <h1>🏛️ ${t("navSchemes")}</h1>
        <p>Understand scheme benefits, eligibility, and how to apply through official government portals.</p>
      </div>
    </header>

    <div class="controls-bar">
      <div class="field">
        <label for="scheme-search">Search schemes</label>
        <input id="scheme-search" class="input" type="search" placeholder="Search by name, insurance, income, soil...">
      </div>
      <div class="field" style="max-width:240px">
        <label for="scheme-filter">Filter by level / state</label>
        <select id="scheme-filter" class="select">
          <option value="all">All Programmes</option>
          <option value="central">Central Government</option>
          <option value="telangana">Telangana</option>
          <option value="andhra-pradesh">Andhra Pradesh</option>
        </select>
      </div>
    </div>

    <div id="schemes-output" class="grid-2"></div>

    <p class="advisory-note"><strong>Safety Reminder:</strong> Official links open external government portals. Never share OTPs or pay unofficial agents to apply for farmer schemes.</p>
  `;

  const search = document.getElementById("scheme-search");
  const filter = document.getElementById("scheme-filter");
  const output = document.getElementById("schemes-output");

  function updateSchemes() {
    const term = search.value.trim().toLowerCase();
    const scope = filter.value;
    const list = SCHEMES_DATA.filter(s => {
      const scopeOk = scope === "all" || s.scope === scope;
      const textOk = !term || `${s.name} ${s.category} ${s.overview} ${s.eligibility}`.toLowerCase().includes(term);
      return scopeOk && textOk;
    });

    if (!list.length) {
      output.innerHTML = `<div style="grid-column:1/-1">${renderEmptyState(
        "No matching schemes",
        "Try clearing your search or switching the filter to All Programmes.",
        `<button type="button" class="btn btn-primary btn-sm" id="reset-schemes-btn">Show All Schemes</button>`
      )}</div>`;
      document.getElementById("reset-schemes-btn")?.addEventListener("click", () => {
        search.value = "";
        filter.value = "all";
        updateSchemes();
      });
      return;
    }

    output.innerHTML = list.map(s => {
      const isSaved = state.saved.schemes.includes(s.id);
      return `
        <article class="card" style="display:flex;flex-direction:column">
          <div style="display:flex;justify-content:space-between;gap:8px;align-items:flex-start;margin-bottom:10px">
            <h2 style="margin:0;font-size:1.15rem">${s.name}</h2>
            <span class="badge">${s.stateLabel}</span>
          </div>
          <p style="margin:0 0 12px;color:var(--text-secondary)">${s.overview}</p>
          <p style="margin:0 0 6px;font-size:0.9rem"><strong>Eligibility:</strong> ${s.eligibility}</p>
          <p style="margin:0 0 6px;font-size:0.9rem"><strong>Benefits:</strong> ${s.benefits}</p>
          <p style="margin:0 0 16px;font-size:0.9rem;flex:1"><strong>How to check:</strong> ${s.howTo}</p>
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap">
            <a href="${s.url}" target="_blank" rel="noopener noreferrer" class="btn btn-primary btn-sm">
              ${s.linkLabel} ↗
            </a>
            <button type="button" class="bookmark-btn save-scheme-btn" data-id="${s.id}" data-label="${s.name}" aria-pressed="${isSaved}">
              ${isSaved ? `★ ${t("btnSaved")}` : `☆ ${t("btnSave")}`}
            </button>
          </div>
        </article>
      `;
    }).join("");

    document.querySelectorAll(".save-scheme-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        const nowSaved = toggleSaved("schemes", btn.dataset.id, btn.dataset.label);
        btn.setAttribute("aria-pressed", String(nowSaved));
        btn.textContent = nowSaved ? `★ ${t("btnSaved")}` : `☆ ${t("btnSave")}`;
      });
    });
  }

  search.addEventListener("input", updateSchemes);
  filter.addEventListener("change", updateSchemes);
  updateSchemes();
}

/* ==========================================================================
   9. AI AGRICULTURE CHATBOT VIEW (with Voice Input & Listen)
   ========================================================================== */
function renderAssistant() {
  mainContent.innerHTML = `
    <header class="page-header">
      <div>
        <p class="page-kicker">24/7 Sample Assistant</p>
        <h1>🤖 ${t("navAssistant")}</h1>
        <p>Ask practical questions about crop diseases, irrigation, mandi prices, weather, soil, or government schemes.</p>
      </div>
      <div class="state-toolbar">
        <button type="button" class="btn btn-secondary btn-sm listen-btn" id="listen-last-bot-btn">🔊 ${t("btnListen")} Last Reply</button>
        <button type="button" class="btn btn-secondary btn-sm" id="clear-chat-btn">Clear Chat</button>
      </div>
    </header>

    <div class="chat-shell">
      <section class="card chat-window" aria-label="Chat conversation">
        <div class="chat-messages" id="chat-messages" aria-live="polite"></div>
        <form class="chat-form" id="chat-form">
          <label for="chat-input" class="sr-only">Ask a farming question</label>
          <input id="chat-input" class="input" type="text" placeholder="Type or speak your farming question..." autocomplete="off" required>
          <button type="button" class="btn btn-secondary mic-btn" id="chat-mic-btn" aria-pressed="false" title="Speak your question">🎤</button>
          <button type="submit" class="btn btn-primary">Send</button>
        </form>
      </section>

      <aside class="card" aria-label="Suggested topics">
        <h2 style="margin-top:0;font-size:1.1rem">Quick Questions</h2>
        <p style="font-size:0.88rem;color:var(--text-secondary)">Tap any topic to test a sample reply:</p>
        <div style="display:flex;flex-direction:column;gap:8px">
          ${CHATBOT_TOPICS.map(topic => `
            <button type="button" class="chip chat-topic-btn" data-key="${topic.key}" style="text-align:left;border-radius:12px">
              ${topic.label}
            </button>
          `).join("")}
        </div>
      </aside>
    </div>
  `;

  const messagesEl = document.getElementById("chat-messages");
  const form = document.getElementById("chat-form");
  const input = document.getElementById("chat-input");
  const micBtn = document.getElementById("chat-mic-btn");
  const listenBtn = document.getElementById("listen-last-bot-btn");

  function renderMessages() {
    messagesEl.innerHTML = state.chatHistory.map(m => `
      <div class="chat-msg ${m.sender}">${m.text}</div>
    `).join("");
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  function sendUserMessage(text, forcedReply = null) {
    const clean = text.trim();
    if (!clean) return;
    state.chatHistory.push({ sender: "user", text: clean });
    renderMessages();

    const typing = document.createElement("div");
    typing.className = "chat-msg bot";
    typing.textContent = "Thinking...";
    messagesEl.appendChild(typing);
    messagesEl.scrollTop = messagesEl.scrollHeight;

    setTimeout(() => {
      let reply = forcedReply;
      if (!reply) {
        const lower = clean.toLowerCase();
        const found = CHATBOT_TOPICS.find(t =>
          lower.includes(t.key) ||
          (t.key === "disease" && (lower.includes("spot") || lower.includes("leaf") || lower.includes("blight"))) ||
          (t.key === "irrigation" && lower.includes("water")) ||
          (t.key === "prices" && (lower.includes("rate") || lower.includes("mandi")))
        );
        reply = found
          ? found.reply
          : "Thanks for your question! In this frontend preview, I provide sample guidance on crop diseases, irrigation, mandi prices, soil health, and government schemes. Try one of the Quick Questions on the right to see detailed sample advice.";
      }
      state.chatHistory.push({ sender: "bot", text: reply });
      renderMessages();
    }, 450);
  }

  form.addEventListener("submit", e => {
    e.preventDefault();
    const val = input.value;
    input.value = "";
    sendUserMessage(val);
  });

  micBtn.addEventListener("click", () => startVoiceInput(input, micBtn, sendUserMessage));

  listenBtn.addEventListener("click", () => {
    const lastBot = [...state.chatHistory].reverse().find(m => m.sender === "bot");
    if (lastBot) speakText(lastBot.text, listenBtn);
  });

  document.querySelectorAll(".chat-topic-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      const topic = CHATBOT_TOPICS.find(t => t.key === btn.dataset.key);
      if (topic) sendUserMessage(topic.label, topic.reply);
    });
  });

  document.getElementById("clear-chat-btn").addEventListener("click", () => {
    state.chatHistory = [{ sender: "bot", text: "Chat cleared. Ask any farming question to preview a response." }];
    renderMessages();
  });

  renderMessages();
}

function renderCurrentRoute() {
  const renderers = {
    home: renderHome,
    disease: renderDisease,
    weather: renderWeather,
    markets: renderMarkets,
    prices: renderPrices,
    soil: renderSoil,
    calendar: renderCalendar,
    schemes: renderSchemes,
    assistant: renderAssistant
  };
  (renderers[state.route] || renderHome)();
}

/* ==========================================================================
   Global Event Listeners & Initialization
   ========================================================================== */
document.addEventListener("click", e => {
  const routeLink = e.target.closest("[data-route]");
  if (routeLink) {
    e.preventDefault();
    navigate(routeLink.dataset.route);
  }
});

languageSelect.addEventListener("change", e => {
  state.lang = e.target.value;
  applyTranslations();
  setActiveNav(state.route);
  renderCurrentRoute();
  showToast(`Language switched to ${e.target.options[e.target.selectedIndex].text}`);
});

textSizeToggle.addEventListener("click", () => {
  state.largeText = !state.largeText;
  saveJson("agrismart_large_text", state.largeText);
  applyTextSize();
  showToast(state.largeText ? "Large text enabled" : "Standard text restored");
});

openProfileBtn.addEventListener("click", () => {
  document.getElementById("prof-name").value = state.profile?.name || "";
  document.getElementById("prof-town").value = state.profile?.town || "Warangal";
  document.getElementById("prof-state").value = state.profile?.state || "Telangana";
  document.getElementById("prof-crop").value = state.profile?.crop || "";
  profileModal.hidden = false;
  document.getElementById("prof-name").focus();
});

closeProfileBtn.addEventListener("click", () => {
  profileModal.hidden = true;
});

profileForm.addEventListener("submit", e => {
  e.preventDefault();
  state.profile = {
    name: document.getElementById("prof-name").value.trim(),
    town: document.getElementById("prof-town").value.trim(),
    state: document.getElementById("prof-state").value,
    crop: document.getElementById("prof-crop").value.trim()
  };
  saveJson("agrismart_profile", state.profile);
  updateProfileButton();
  profileModal.hidden = true;
  renderCurrentRoute();
  showToast(`Preview profile saved for ${state.profile.name}`);
});

resetProfileBtn.addEventListener("click", () => {
  state.profile = null;
  saveJson("agrismart_profile", null);
  updateProfileButton();
  profileModal.hidden = true;
  renderCurrentRoute();
  showToast("Preview profile cleared");
});

openSidebarBtn.addEventListener("click", openMobileSidebar);
closeSidebarBtn.addEventListener("click", closeMobileSidebar);
sidebarBackdrop.addEventListener("click", closeMobileSidebar);

document.addEventListener("keydown", e => {
  if (e.key === "Escape") {
    if (!profileModal.hidden) {
      profileModal.hidden = true;
      openProfileBtn.focus();
    } else if (sidebar.classList.contains("open")) {
      closeMobileSidebar();
      openSidebarBtn.focus();
    }
  }
});

window.addEventListener("hashchange", () => {
  const hashRoute = window.location.hash.replace("#", "");
  if (hashRoute && hashRoute !== state.route) {
    navigate(hashRoute);
  }
});

// Initialize
applyTextSize();
applyTranslations();
const initialHash = window.location.hash.replace("#", "") || "home";
navigate(initialHash);
