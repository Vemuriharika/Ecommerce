/**
 * WatsonMart — AI Chat Widget
 * Communicates with Leo_Agent via the Flask /chat endpoint.
 *
 * Requires:
 *   • Bootstrap Icons (already loaded in base.html)
 *   • /chat  POST  – send a message
 *   • /chat/history GET – restore previous messages
 *   • /chat/reset POST – clear conversation
 */

(function () {
  'use strict';

  // ── Constants ──────────────────────────────────────────────────────────────
  const CHAT_URL         = '/chat';
  const HISTORY_URL      = '/chat/history';
  const RESET_URL        = '/chat/reset';
  const AGENT_NAME       = (window.WATSONX_AGENT_NAME || 'Leo').trim();
  const STORAGE_KEY      = 'watsonx-chat-open';

  // Quick-reply suggestions shown in the welcome banner
  const QUICK_REPLIES = [
    '🛍️ Show me products',
    '🔍 Search laptops',
    '🛒 View my cart',
    '📦 Track my order',
    '⭐ Recommend something',
  ];

  // ── DOM references (filled after DOMContentLoaded) ─────────────────────────
  let widget, toggleBtn, notifDot, chatWindow;
  let messagesEl, typingEl, inputEl, sendBtn;

  // ── State ──────────────────────────────────────────────────────────────────
  let isOpen      = false;
  let isSending   = false;

  // ── Utility: format timestamp ──────────────────────────────────────────────
  function fmtTime(isoStr) {
    try {
      const d = isoStr ? new Date(isoStr) : new Date();
      return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    } catch (e) {
      return '';
    }
  }

  // ── Utility: escape HTML to prevent XSS ───────────────────────────────────
  function escHtml(str) {
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  // ── Render one message row ─────────────────────────────────────────────────
  function renderMessage(role, text, ts) {
    const isUser  = role === 'user';
    const rowCls  = isUser ? 'chat-msg-row user' : 'chat-msg-row ai';
    const avatCls = isUser ? 'chat-msg-avatar user-avatar' : 'chat-msg-avatar ai-avatar';
    const avatIcon = isUser ? 'bi-person-fill' : 'bi-robot';
    const timeStr  = fmtTime(ts);

    const row = document.createElement('div');
    row.className = rowCls;
    row.innerHTML = `
      <div class="${avatCls}">
        <i class="bi ${avatIcon}"></i>
      </div>
      <div>
        <div class="chat-msg-bubble">${escHtml(text)}</div>
        ${timeStr ? `<div class="chat-msg-ts">${timeStr}</div>` : ''}
      </div>`;
    return row;
  }

  // ── Append a message and scroll to bottom ─────────────────────────────────
  function appendMessage(role, text, ts) {
    // Remove welcome banner once conversation starts
    const welcome = messagesEl.querySelector('.chat-welcome-wrap');
    if (welcome && role === 'user') welcome.remove();

    messagesEl.appendChild(renderMessage(role, text, ts || new Date().toISOString()));
    scrollToBottom();
  }

  function scrollToBottom() {
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  // ── Typing indicator ───────────────────────────────────────────────────────
  function showTyping() {
    typingEl.classList.add('visible');
    scrollToBottom();
  }

  function hideTyping() {
    typingEl.classList.remove('visible');
  }

  // ── Send a message to the Flask /chat endpoint ─────────────────────────────
  async function sendMessage(text) {
    if (!text.trim() || isSending) return;

    isSending = true;
    sendBtn.disabled = true;
    inputEl.disabled = true;

    appendMessage('user', text);
    inputEl.value = '';
    autoResizeTextarea();

    showTyping();

    try {
      const resp = await fetch(CHAT_URL, {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({ message: text }),
      });

      const data = await resp.json().catch(() => ({
        success: false,
        reply:   'Received an unexpected response. Please try again.',
      }));

      hideTyping();

      if (data.success) {
        appendMessage('assistant', data.reply, data.ts);
      } else {
        appendMessage('assistant', data.reply || 'Something went wrong. Please try again.', data.ts);
      }
    } catch (err) {
      hideTyping();
      appendMessage(
        'assistant',
        '⚠️ Could not reach Leo right now. Please check your connection and try again.',
        null,
      );
      console.error('[ChatWidget] Fetch error:', err);
    } finally {
      isSending = false;
      sendBtn.disabled = false;
      inputEl.disabled = false;
      inputEl.focus();
    }
  }

  // ── Load history from the server (restores cross-page persistence) ─────────
  async function loadHistory() {
    try {
      const resp = await fetch(HISTORY_URL);
      if (!resp.ok) return;
      const data = await resp.json();
      if (!data.success || !Array.isArray(data.history) || data.history.length === 0) return;

      // Remove welcome banner — there are real messages
      const welcome = messagesEl.querySelector('.chat-welcome-wrap');
      if (welcome) welcome.remove();

      data.history.forEach(({ role, text, ts }) => {
        messagesEl.appendChild(renderMessage(role, text, ts));
      });
      scrollToBottom();
    } catch (e) {
      /* non-critical — silently ignore */
    }
  }

  // ── Reset conversation ─────────────────────────────────────────────────────
  async function resetConversation() {
    try {
      await fetch(RESET_URL, { method: 'POST' });
    } catch (e) { /* ignore */ }

    // Rebuild messages area
    messagesEl.innerHTML = '';
    renderWelcomeBanner();
    scrollToBottom();
  }

  // ── Render the welcome banner with quick replies ───────────────────────────
  function renderWelcomeBanner() {
    const wrap = document.createElement('div');
    wrap.className = 'chat-welcome-wrap';

    const banner = document.createElement('div');
    banner.className = 'chat-welcome';
    banner.innerHTML = `
      <strong>👋 Hi! I'm ${escHtml(AGENT_NAME)}</strong>
      Your AI shopping assistant. How can I help you today?`;

    const chips = document.createElement('div');
    chips.className = 'chat-quick-replies';
    QUICK_REPLIES.forEach(label => {
      const btn = document.createElement('button');
      btn.className = 'chat-chip';
      btn.textContent = label;
      btn.addEventListener('click', () => {
        // Strip the emoji prefix for the actual query
        const query = label.replace(/^[\p{Emoji}\s]+/u, '').trim();
        sendMessage(query);
      });
      chips.appendChild(btn);
    });

    wrap.appendChild(banner);
    wrap.appendChild(chips);
    messagesEl.appendChild(wrap);
  }

  // ── Toggle open / closed ───────────────────────────────────────────────────
  function openChat() {
    isOpen = true;
    chatWindow.classList.add('open');
    toggleBtn.setAttribute('aria-expanded', 'true');
    toggleBtn.title = 'Close AI Assistant';
    notifDot.classList.remove('visible');

    // Update toggle icon — show X when open
    toggleBtn.querySelector('i').className = 'bi bi-x-lg';

    // Persist state and focus input
    try { sessionStorage.setItem(STORAGE_KEY, '1'); } catch (e) {}
    inputEl.focus();
  }

  function closeChat() {
    isOpen = false;
    chatWindow.classList.remove('open');
    toggleBtn.setAttribute('aria-expanded', 'false');
    toggleBtn.title = 'Chat with Leo — AI Assistant';

    // Restore robot icon
    toggleBtn.querySelector('i').className = 'bi bi-robot';

    try { sessionStorage.removeItem(STORAGE_KEY); } catch (e) {}
  }

  function toggleChat() {
    if (isOpen) { closeChat(); } else { openChat(); }
  }

  // ── Auto-resize textarea ───────────────────────────────────────────────────
  function autoResizeTextarea() {
    inputEl.style.height = 'auto';
    inputEl.style.height = Math.min(inputEl.scrollHeight, 100) + 'px';
  }

  // ── Build the widget DOM ───────────────────────────────────────────────────
  function buildWidget() {
    widget = document.createElement('div');
    widget.id = 'watsonx-chat-widget';
    widget.setAttribute('role', 'complementary');
    widget.setAttribute('aria-label', `${AGENT_NAME} AI Chat Widget`);

    widget.innerHTML = `
      <!-- Chat Window -->
      <div id="chat-window" role="dialog" aria-modal="false" aria-label="${escHtml(AGENT_NAME)} Chat">

        <!-- Header -->
        <div id="chat-header">
          <div class="chat-header-avatar">
            <i class="bi bi-robot"></i>
          </div>
          <div class="chat-header-info">
            <div class="chat-header-name">${escHtml(AGENT_NAME)}</div>
            <div class="chat-header-status">
              <span class="chat-status-dot"></span>
              IBM watsonx Orchestrate
            </div>
          </div>
          <div class="chat-header-actions">
            <button class="chat-header-btn" id="chat-reset-btn" title="Start new conversation">
              <i class="bi bi-arrow-counterclockwise"></i>
            </button>
            <button class="chat-header-btn" id="chat-close-btn" title="Close chat">
              <i class="bi bi-x-lg"></i>
            </button>
          </div>
        </div>

        <!-- Messages -->
        <div id="chat-messages" aria-live="polite" aria-label="Chat messages"></div>

        <!-- Typing Indicator -->
        <div class="chat-msg-row ai" id="chat-typing">
          <div class="chat-msg-avatar ai-avatar">
            <i class="bi bi-robot"></i>
          </div>
          <div class="typing-bubble">
            <span class="typing-dot"></span>
            <span class="typing-dot"></span>
            <span class="typing-dot"></span>
          </div>
        </div>

        <!-- Input Bar -->
        <div id="chat-input-bar">
          <textarea
            id="chat-input"
            rows="1"
            placeholder="Ask Leo anything…"
            aria-label="Type your message"
            maxlength="2000"
          ></textarea>
          <button id="chat-send-btn" aria-label="Send message" title="Send">
            <i class="bi bi-send-fill"></i>
          </button>
        </div>

        <!-- Footer -->
        <div id="chat-footer">
          Powered by <a href="https://www.ibm.com/watsonx" target="_blank" rel="noopener">IBM watsonx</a>
        </div>

      </div>

      <!-- Floating Toggle Button -->
      <button
        id="chat-toggle-btn"
        aria-haspopup="dialog"
        aria-expanded="false"
        aria-label="Chat with ${escHtml(AGENT_NAME)} — AI Assistant"
        title="Chat with ${escHtml(AGENT_NAME)} — AI Assistant"
      >
        <i class="bi bi-robot"></i>
        <span id="chat-notif-dot" aria-hidden="true"></span>
      </button>
    `;

    document.body.appendChild(widget);
  }

  // ── Wire up all event listeners ────────────────────────────────────────────
  function wireEvents() {
    toggleBtn  = document.getElementById('chat-toggle-btn');
    notifDot   = document.getElementById('chat-notif-dot');
    chatWindow = document.getElementById('chat-window');
    messagesEl = document.getElementById('chat-messages');
    typingEl   = document.getElementById('chat-typing');
    inputEl    = document.getElementById('chat-input');
    sendBtn    = document.getElementById('chat-send-btn');

    // Toggle open / close
    toggleBtn.addEventListener('click', toggleChat);

    // Close button in header
    document.getElementById('chat-close-btn').addEventListener('click', closeChat);

    // Reset / new conversation
    document.getElementById('chat-reset-btn').addEventListener('click', resetConversation);

    // Send on button click
    sendBtn.addEventListener('click', () => sendMessage(inputEl.value));

    // Send on Enter (Shift+Enter adds a newline)
    inputEl.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage(inputEl.value);
      }
    });

    // Auto-grow textarea
    inputEl.addEventListener('input', autoResizeTextarea);

    // Close on Escape
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && isOpen) closeChat();
    });

    // Close when clicking outside the widget
    document.addEventListener('click', (e) => {
      if (isOpen && !widget.contains(e.target)) closeChat();
    });
  }

  // ── Initialise ─────────────────────────────────────────────────────────────
  async function init() {
    buildWidget();
    wireEvents();

    // Populate the welcome banner before loading history
    renderWelcomeBanner();

    // Restore previous messages from the Flask session
    await loadHistory();

    // Re-open if user had the widget open on previous page
    try {
      if (sessionStorage.getItem(STORAGE_KEY) === '1') openChat();
    } catch (e) {}
  }

  // Run after DOM is ready
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }

})();
