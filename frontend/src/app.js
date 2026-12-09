const API_BASE_URL = `https://assistent-api-390862572178.northamerica-south1.run.app/api/v1`;
const AUTH_KEY = "technova_auth_v1";
const THREAD_KEY = "technova_thread_v1";
const state = { token: localStorage.getItem(AUTH_KEY) || "", user: localStorage.getItem("technova_user_v1") || "", isOpen: false, isSending: false, messages: [] };

function threadId() {
  const key = `${THREAD_KEY}_${state.user}`;
  let id = localStorage.getItem(key);
  if (!id) {
    id = crypto.randomUUID ? crypto.randomUUID() : `thread-${Date.now()}-${Math.random().toString(36).slice(2)}`;
    localStorage.setItem(key, id);
  }
  return id;
}
function formatTime(date = new Date()) { return date.toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" }); }
const el = {
  loginWindow: document.getElementById("login-window"), loginForm: document.getElementById("login-form"), loginError: document.getElementById("login-error"),
  loginOpen: document.getElementById("login-open-btn"), chatWindow: document.getElementById("chat-window"), chatFab: document.getElementById("chat-fab"),
  headerOpen: document.getElementById("header-open-chat"), heroOpen: document.getElementById("hero-open-chat"), close: document.getElementById("close-chat-btn"),
  logout: document.getElementById("logout-btn"), messages: document.getElementById("chat-messages"), welcome: document.getElementById("chat-welcome"),
  stream: document.getElementById("messages-stream"), typing: document.getElementById("typing-indicator"), form: document.getElementById("chat-form"),
  input: document.getElementById("chat-input"), send: document.getElementById("chat-send-btn"), badge: document.getElementById("thread-badge"), prompts: document.querySelectorAll(".quick-prompt-btn"),
};

function setChatOpen(open) {
  if (open && !state.token) { el.loginWindow.hidden = false; return; }
  state.isOpen = open; el.chatWindow.hidden = !open; el.chatFab.setAttribute("aria-expanded", String(open));
  if (open) { render(); el.input.focus(); }
}
function render() {
  el.badge.textContent = `Conversa: ${threadId().slice(0, 8)}`;
  el.welcome.hidden = state.messages.length > 0; el.stream.hidden = !state.messages.length; el.stream.innerHTML = "";
  state.messages.forEach((msg) => {
    const row = document.createElement("div"); row.className = `msg-row ${msg.role}${msg.blocked ? " blocked" : ""}`;
    const bubble = document.createElement("div"); bubble.className = "msg-bubble"; bubble.textContent = msg.content;
    const meta = document.createElement("span"); meta.className = "msg-meta";
    meta.textContent = `${msg.role === "user" ? "Você" : "Assistente Tech Nova"}${msg.blocked && msg.category ? ` • bloqueio (${msg.category})` : ""} • ${msg.time}`;
    row.append(bubble, meta); el.stream.appendChild(row);
  });
  el.typing.hidden = !state.isSending; el.messages.scrollTop = el.messages.scrollHeight;
  el.input.style.height = "auto"; el.input.style.height = `${Math.min(el.input.scrollHeight, 110)}px`;
  el.send.disabled = state.isSending || !el.input.value.trim();
}
function setAuthenticated(token, user) {
  state.token = token; state.user = user.toLowerCase(); localStorage.setItem(AUTH_KEY, token); localStorage.setItem("technova_user_v1", state.user);
  const key = `technova_messages_${state.user}`;
  try { state.messages = JSON.parse(localStorage.getItem(key) || "[]"); } catch { state.messages = []; }
  el.loginWindow.hidden = true; el.loginOpen.hidden = true; el.headerOpen.hidden = false; el.chatFab.hidden = false;
  render();
}
function logout() {
  localStorage.removeItem(AUTH_KEY); state.token = ""; state.messages = []; state.isOpen = false;
  el.chatWindow.hidden = true; el.chatFab.hidden = true; el.headerOpen.hidden = true; el.loginOpen.hidden = false; el.loginWindow.hidden = true;
}
function persist() { if (state.token) localStorage.setItem(`technova_messages_${state.user}`, JSON.stringify(state.messages)); }
async function sendMessage(rawText) {
  const message = rawText.trim(); if (!message || state.isSending || !state.token) return;
  state.messages.push({ role: "user", content: message, time: formatTime() });
  el.input.value = ""; state.isSending = true; persist(); render();
  try {
    const response = await fetch(`${API_BASE_URL}/agent/chat`, { method: "POST", headers: { "Content-Type": "application/json", Authorization: `Bearer ${state.token}` }, body: JSON.stringify({ message, thread_id: threadId() }) });
    if (response.status === 401) { logout(); el.loginError.textContent = "Sua sessão expirou. Entre novamente."; el.loginError.hidden = false; el.loginWindow.hidden = false; return; }
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(typeof data.detail === "string" ? data.detail : `Erro HTTP ${response.status}`);
    state.messages.push({ role: "agent", content: data.reply || "Sem resposta do assistente.", time: formatTime(), blocked: Boolean(data.blocked), category: data.guardrail_category || null });
  } catch (error) {
    state.messages.push({ role: "agent", content: `Não foi possível processar a mensagem: ${error.message || "falha de conexão"}.`, time: formatTime(), blocked: true, category: "api" });
  } finally { state.isSending = false; persist(); render(); }
}
el.loginOpen.addEventListener("click", () => { el.loginWindow.hidden = !el.loginWindow.hidden; });
el.loginForm.addEventListener("submit", async (event) => {
  event.preventDefault(); el.loginError.hidden = true;
  const body = new URLSearchParams({ username: document.getElementById("login-email").value, password: document.getElementById("login-password").value });
  try {
    const response = await fetch(`${API_BASE_URL}/auth/login`, { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body });
    const data = await response.json().catch(() => ({})); if (!response.ok) throw new Error(response.status === 401 ? "E-mail ou senha inválidos." : (data.detail || `Erro HTTP ${response.status}`));
    setAuthenticated(data.access_token, document.getElementById("login-email").value);
  } catch (error) { el.loginError.textContent = error.message || "Não foi possível entrar."; el.loginError.hidden = false; }
});
el.chatFab.addEventListener("click", () => setChatOpen(!state.isOpen));
el.headerOpen.addEventListener("click", () => setChatOpen(true)); el.heroOpen.addEventListener("click", () => setChatOpen(true)); el.close.addEventListener("click", () => setChatOpen(false)); el.logout.addEventListener("click", logout);
el.input.addEventListener("input", render); el.input.addEventListener("keydown", (event) => { if (event.key === "Enter" && !event.shiftKey) { event.preventDefault(); sendMessage(el.input.value); } });
el.form.addEventListener("submit", (event) => { event.preventDefault(); sendMessage(el.input.value); });
el.prompts.forEach((btn) => btn.addEventListener("click", () => sendMessage(btn.dataset.prompt || "")));
if (state.token && state.user) setAuthenticated(state.token, state.user);
else { logout(); }

const THEME_KEY = "technova_theme_v1";
const themeToggle = document.getElementById("theme-toggle");

function applyTheme(theme) {
  const isDark = theme === "dark";
  if (isDark) document.documentElement.setAttribute("data-theme", "dark");
  else document.documentElement.removeAttribute("data-theme");
  if (themeToggle) {
    themeToggle.setAttribute("aria-pressed", String(isDark));
    themeToggle.setAttribute("aria-label", isDark ? "Ativar modo claro" : "Ativar modo noturno");
    themeToggle.title = isDark ? "Alternar para modo claro" : "Alternar para modo noturno";
  }
}

applyTheme(localStorage.getItem(THEME_KEY) === "dark" ? "dark" : "light");

if (themeToggle) {
  themeToggle.addEventListener("click", () => {
    const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
    localStorage.setItem(THEME_KEY, next);
    applyTheme(next);
  });
}

const loginCloseBtn = document.getElementById("login-close-btn");
if (loginCloseBtn) {
  loginCloseBtn.addEventListener("click", () => {
    el.loginWindow.hidden = true;
  });
}
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && !el.loginWindow.hidden) {
    el.loginWindow.hidden = true;
  }
});
