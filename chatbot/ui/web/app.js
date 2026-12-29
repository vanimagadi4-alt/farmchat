const state = { lang: "en" };
const titles = { home: "Home", chatbot: "Chatbot", crops: "Crops", diseases: "Diseases", weather: "Weather", schemes: "Schemes", history: "History", settings: "Settings" };

function escapeHtml(value) {
  const div = document.createElement("div");
  div.textContent = String(value ?? "");
  return div.innerHTML;
}

async function api(path, options) {
  const response = await fetch(path, options);
  if (!response.ok) throw new Error(`Request failed: ${response.status}`);
  return response.json();
}

function showView(name) {
  document.querySelectorAll(".view").forEach(el => el.classList.toggle("active", el.id === name));
  document.querySelectorAll("nav button").forEach(el => el.classList.toggle("active", el.dataset.view === name));
  document.querySelector("#title").textContent = titles[name];
  if (name === "history") loadHistory();
  if (name === "crops") loadCrops();
  if (name === "diseases") loadDiseases();
  if (name === "schemes") loadSchemes();
  if (name === "weather") loadWeather();
}

document.querySelectorAll("nav button").forEach(button => {
  button.addEventListener("click", () => showView(button.dataset.view));
});

document.querySelector("#language").addEventListener("change", event => {
  state.lang = event.target.value;
  api("/api/preferences", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ language: state.lang })
  });
});

function addHomeCard(name, label) {
  const button = document.createElement("button");
  button.className = "tile";
  button.textContent = label;
  button.addEventListener("click", () => showView(name));
  document.querySelector("#homeCards").appendChild(button);
}

[
  ["chatbot", "AI Chatbot"], ["crops", "Crop Guidance"],
  ["diseases", "Disease Help"], ["weather", "Weather"],
  ["schemes", "Government Schemes"], ["history", "Chat History"]
].forEach(([name, label]) => addHomeCard(name, label));

document.querySelector("#chatForm").addEventListener("submit", async event => {
  event.preventDefault();
  const input = document.querySelector("#chatInput");
  const message = input.value.trim();
  if (!message) return;

  const messages = document.querySelector("#messages");
  messages.insertAdjacentHTML("beforeend", `<div class="bubble user">${escapeHtml(message)}</div>`);
  input.value = "";

  try {
    const result = await api("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, lang: state.lang })
    });
    messages.insertAdjacentHTML("beforeend", `<div class="bubble bot">${escapeHtml(result.bot_response)}</div>`);
  } catch (error) {
    messages.insertAdjacentHTML("beforeend", `<div class="bubble bot">Unable to contact the chatbot service.</div>`);
  }
  messages.scrollTop = messages.scrollHeight;
});

async function loadCrops(query = "") {
  const data = await api(`/api/crops?lang=${state.lang}&q=${encodeURIComponent(query)}`);
  document.querySelector("#cropList").innerHTML = data.items.map(item => `
    <article class="card">
      <h3>${escapeHtml(item.name)}</h3>
      <b>Season:</b> ${escapeHtml(item.season)}<br>
      <b>Climate:</b> ${escapeHtml(item.climate)}<br>
      <b>Soil:</b> ${escapeHtml(item.soil)}<br>
      <b>Irrigation:</b> ${escapeHtml(item.irrigation)}<br>
      <b>Fertilizer:</b> ${escapeHtml(item.fertilizer)}
    </article>
  `).join("") || '<article class="card">No crops found.</article>';
}

async function loadDiseases(query = "") {
  const data = await api(`/api/diseases?lang=${state.lang}&q=${encodeURIComponent(query)}`);
  document.querySelector("#diseaseList").innerHTML = data.items.map(item => `
    <article class="card">
      <h3>${escapeHtml(item.name)} (${escapeHtml(item.crop)})</h3>
      <b>Symptoms:</b> ${escapeHtml(item.symptoms)}<br><br>
      <b>Prevention:</b> ${escapeHtml(item.prevention)}<br><br>
      <b>Expert note:</b> ${escapeHtml(item.expert_note)}
    </article>
  `).join("") || '<article class="card">No diseases found.</article>';
}

async function loadSchemes(query = "") {
  const data = await api(`/api/schemes?lang=${state.lang}&q=${encodeURIComponent(query)}`);
  document.querySelector("#schemeList").innerHTML = data.items.map(item => `
    <article class="card">
      <h3>${escapeHtml(item.name)}</h3>
      <b>Benefit:</b> ${escapeHtml(item.benefit)}<br><br>
      <b>Eligibility:</b> ${escapeHtml(item.eligibility)}<br><br>
      <b>How to apply:</b> ${escapeHtml(item.how_to_apply)}<br>
      <a href="${escapeHtml(item.portal)}" target="_blank" rel="noopener">Official portal</a>
    </article>
  `).join("") || '<article class="card">No schemes found.</article>';
}

async function loadWeather() {
  const city = document.querySelector("#cityInput").value.trim() || "Bengaluru";
  const data = await api(`/api/weather?city=${encodeURIComponent(city)}`);
  document.querySelector("#weatherData").innerHTML = `
    <article class="card">
      <h3>${escapeHtml(data.city)}, ${escapeHtml(data.country)}</h3>
      <h2>${escapeHtml(data.temp_c)} °C</h2>
      <p>${escapeHtml(data.condition)} | Humidity ${escapeHtml(data.humidity)}% | Wind ${escapeHtml(data.wind_kmh)} km/h</p>
      <p><b>${escapeHtml(data.source_note)}</b></p>
    </article>
    <article class="card">
      <h3>Farming advice</h3>
      ${data.advice.map(tip => `<p>${escapeHtml(tip)}</p>`).join("")}
    </article>
    <article class="card">
      <h3>5-day forecast</h3>
      ${data.forecast.map(day => `<p>${escapeHtml(day.date)} — ${escapeHtml(day.condition)}, ${escapeHtml(day.temp_c)} °C</p>`).join("")}
    </article>
  `;
}

async function loadHistory() {
  const data = await api("/api/history?limit=100");
  document.querySelector("#historyList").innerHTML = data.items.map(item => `
    <article class="card">
      <b>You:</b> ${escapeHtml(item.user_message)}<br>
      <b>Bot:</b> ${escapeHtml(item.bot_response)}<br>
      <small>${escapeHtml(item.intent)} | ${escapeHtml(item.timestamp)}</small>
    </article>
  `).join("") || '<article class="card">No saved chats.</article>';
}

document.querySelector("#cropSearch").addEventListener("input", event => loadCrops(event.target.value));
document.querySelector("#diseaseSearch").addEventListener("input", event => loadDiseases(event.target.value));
document.querySelector("#schemeSearch").addEventListener("input", event => loadSchemes(event.target.value));
document.querySelector("#weatherButton").addEventListener("click", loadWeather);

document.querySelector("#clearHistory").addEventListener("click", async () => {
  await api("/api/history/clear", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: "{}"
  });
  loadHistory();
});

document.querySelector("#saveSettings").addEventListener("click", async () => {
  await api("/api/preferences", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      city: document.querySelector("#settingCity").value,
      openweather_api_key: document.querySelector("#settingKey").value
    })
  });
  alert("Settings saved.");
});
