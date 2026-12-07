const API_BASE_URL = "http://127.0.0.1:8000/api/v1";
const STORAGE_KEY = "technova_chat_threads_v1";
const ACTIVE_THREAD_KEY = "technova_active_thread_v1";

function createThreadId() {
  if (typeof crypto !== "undefined" && typeof crypto.randomUUID === "function") {
    return crypto.randomUUID();
  }
  return `thread-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
}

function formatTime(date = new Date()) {
  return date.toLocaleTimeString("pt-BR", {
    hour: "2-digit",
    minute: "2-digit",
  });
}

function loadThreads() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    const parsed = raw ? JSON.parse(raw) : [];
    if (Array.isArray(parsed) && parsed.length > 0) {
      return parsed;
    }
  } catch {
    // Ignora storage corrompido
  }

  return [
    {
      id: createThreadId(),
      title: "Nova conversa",
      updatedAt: Date.now(),
      messages: [],
    },
  ];
}

function saveThreads(threads, activeThreadId) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(threads));
    localStorage.setItem(ACTIVE_THREAD_KEY, activeThreadId);
  } catch {
    // Ignora erros de cota do storage
  }
}

const state = {
  threads: loadThreads(),
  activeThreadId: localStorage.getItem(ACTIVE_THREAD_KEY) || "",
  isOpen: false,
  isSending: false,
  isHistoryOpen: false,
};

if (!state.threads.some((t) => t.id === state.activeThreadId)) {
  state.activeThreadId = state.threads[0].id;
}

const el = {
  chatFab: document.getElementById("chat-fab"),
  chatWindow: document.getElementById("chat-window"),
  headerOpenChat: document.getElementById("header-open-chat"),
  heroOpenChat: document.getElementById("hero-open-chat"),
  closeChatBtn: document.getElementById("close-chat-btn"),
  newThreadBtn: document.getElementById("new-thread-btn"),
  toggleHistoryBtn: document.getElementById("toggle-history-btn"),
  historyPanel: document.getElementById("history-panel"),
  clearAllThreadsBtn: document.getElementById("clear-all-threads-btn"),
  threadList: document.getElementById("thread-list"),
  threadBadge: document.getElementById("thread-badge"),
  chatMessages: document.getElementById("chat-messages"),
  chatWelcome: document.getElementById("chat-welcome"),
  messagesStream: document.getElementById("messages-stream"),
  typingIndicator: document.getElementById("typing-indicator"),
  chatForm: document.getElementById("chat-form"),
  chatInput: document.getElementById("chat-input"),
  chatSendBtn: document.getElementById("chat-send-btn"),
  quickPromptBtns: document.querySelectorAll(".quick-prompt-btn"),
};

function getActiveThread() {
  return (
    state.threads.find((t) => t.id === state.activeThreadId) || state.threads[0]
  );
}

function setChatOpen(open) {
  state.isOpen = open;
  el.chatWindow.hidden = !open;
  el.chatFab.setAttribute("aria-expanded", String(open));
  if (open) {
    renderChat();
    el.chatInput.focus();
  }
}

function autoResizeInput() {
  el.chatInput.style.height = "auto";
  el.chatInput.style.height = `${Math.min(el.chatInput.scrollHeight, 110)}px`;
  el.chatSendBtn.disabled =
    state.isSending || el.chatInput.value.trim().length === 0;
}

function renderThreadList() {
  el.threadList.innerHTML = "";
  state.threads.forEach((thread) => {
    const li = document.createElement("li");
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = `thread-item-btn${
      thread.id === state.activeThreadId ? " active" : ""
    }`;

    const titleSpan = document.createElement("span");
    titleSpan.className = "thread-item-title";
    titleSpan.textContent = thread.title;

    const countSpan = document.createElement("span");
    countSpan.className = "thread-item-count";
    countSpan.textContent = `${thread.messages.length} msg`;

    btn.appendChild(titleSpan);
    btn.appendChild(countSpan);
    btn.addEventListener("click", () => {
      state.activeThreadId = thread.id;
      state.isHistoryOpen = false;
      el.historyPanel.hidden = true;
      saveThreads(state.threads, state.activeThreadId);
      renderChat();
    });

    li.appendChild(btn);
    el.threadList.appendChild(li);
  });
}

function renderChat() {
  const thread = getActiveThread();
  el.threadBadge.textContent = `Thread: ${thread.id.slice(0, 8)}`;
  renderThreadList();

  if (thread.messages.length === 0) {
    el.chatWelcome.hidden = false;
    el.messagesStream.hidden = true;
    el.messagesStream.innerHTML = "";
  } else {
    el.chatWelcome.hidden = true;
    el.messagesStream.hidden = false;
    el.messagesStream.innerHTML = "";

    thread.messages.forEach((msg) => {
      const row = document.createElement("div");
      row.className = `msg-row ${msg.role}${msg.blocked ? " blocked" : ""}`;

      const bubble = document.createElement("div");
      bubble.className = "msg-bubble";
      bubble.textContent = msg.content;

      const meta = document.createElement("span");
      meta.className = "msg-meta";
      const author = msg.role === "user" ? "Você" : "Assistente Tech Nova";
      const tag = msg.blocked && msg.category ? ` • bloqueio (${msg.category})` : "";
      meta.textContent = `${author}${tag} • ${msg.time}`;

      row.appendChild(bubble);
      row.appendChild(meta);
      el.messagesStream.appendChild(row);
    });
  }

  el.typingIndicator.hidden = !state.isSending;
  el.chatMessages.scrollTop = el.chatMessages.scrollHeight;
  autoResizeInput();
}

function startNewThread() {
  const newThread = {
    id: createThreadId(),
    title: "Nova conversa",
    updatedAt: Date.now(),
    messages: [],
  };
  state.threads.unshift(newThread);
  state.activeThreadId = newThread.id;
  state.isHistoryOpen = false;
  el.historyPanel.hidden = true;
  saveThreads(state.threads, state.activeThreadId);
  renderChat();
  el.chatInput.focus();
}

function clearAllThreads() {
  const freshThread = {
    id: createThreadId(),
    title: "Nova conversa",
    updatedAt: Date.now(),
    messages: [],
  };
  state.threads = [freshThread];
  state.activeThreadId = freshThread.id;
  saveThreads(state.threads, state.activeThreadId);
  renderChat();
}

async function sendMessage(rawText) {
  const text = rawText.trim();
  if (!text || state.isSending) return;

  const thread = getActiveThread();
  if (thread.messages.length === 0) {
    thread.title = text.length > 32 ? `${text.slice(0, 32)}...` : text;
  }

  thread.messages.push({
    role: "user",
    content: text,
    time: formatTime(),
  });
  thread.updatedAt = Date.now();

  el.chatInput.value = "";
  state.isSending = true;
  saveThreads(state.threads, state.activeThreadId);
  renderChat();

  try {
    const response = await fetch(`${API_BASE_URL}/agent/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: text,
        thread_id: thread.id,
      }),
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => null);
      const detail =
        errorData && typeof errorData.detail === "string"
          ? errorData.detail
          : `Erro HTTP ${response.status}`;
      thread.messages.push({
        role: "agent",
        content: `Não foi possível processar a solicitação (${detail}).`,
        time: formatTime(),
        blocked: true,
        category: `http_${response.status}`,
      });
      return;
    }

    const data = await response.json();
    if (data.thread_id && data.thread_id !== thread.id) {
      thread.id = data.thread_id;
      state.activeThreadId = data.thread_id;
    }

    thread.messages.push({
      role: "agent",
      content: data.reply || "Sem resposta do assistente.",
      time: formatTime(),
      blocked: Boolean(data.blocked),
      category: data.guardrail_category || null,
    });
  } catch (error) {
    console.error("Erro ao enviar mensagem para a API:", error);
    thread.messages.push({
      role: "agent",
      content:
        "Não foi possível conectar à API da Clínica Tech Nova. Verifique se o backend está rodando em http://127.0.0.1:8000.",
      time: formatTime(),
      blocked: true,
      category: "offline",
    });
  } finally {
    state.isSending = false;
    thread.updatedAt = Date.now();
    saveThreads(state.threads, state.activeThreadId);
    renderChat();
  }
}

// Eventos
el.chatFab.addEventListener("click", () => setChatOpen(!state.isOpen));
el.headerOpenChat.addEventListener("click", () => setChatOpen(true));
el.heroOpenChat.addEventListener("click", () => setChatOpen(true));
el.closeChatBtn.addEventListener("click", () => setChatOpen(false));
el.newThreadBtn.addEventListener("click", startNewThread);
el.clearAllThreadsBtn.addEventListener("click", clearAllThreads);

el.toggleHistoryBtn.addEventListener("click", () => {
  state.isHistoryOpen = !state.isHistoryOpen;
  el.historyPanel.hidden = !state.isHistoryOpen;
});

el.chatInput.addEventListener("input", autoResizeInput);
el.chatInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    if (!el.chatSendBtn.disabled) {
      sendMessage(el.chatInput.value);
    }
  }
});

el.chatForm.addEventListener("submit", (event) => {
  event.preventDefault();
  sendMessage(el.chatInput.value);
});

el.quickPromptBtns.forEach((btn) => {
  btn.addEventListener("click", () => {
    const prompt = btn.dataset.prompt || "";
    sendMessage(prompt);
  });
});

renderChat();

