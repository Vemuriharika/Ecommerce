# WatsonMart — AI Chat Widget (Leo_Agent)

This document explains how to configure, run, and extend the IBM watsonx Orchestrate-powered floating AI chat widget that appears on every page of WatsonMart.

---

## Architecture Overview

```
Browser (chat-widget.js)
        │  POST /chat  { message }
        ▼
Flask Blueprint  (chat.py)
        │  send_message(user_message, session_id)
        ▼
watsonx_service.py
        │  1. IAM token (IBM Cloud API key → Bearer token)
        │  2. POST /v2/assistants/{AGENT_ID}/sessions/{SESSION_ID}/message
        ▼
IBM watsonx Orchestrate — Leo_Agent
```

Credentials never leave the server. The browser only ever receives text replies.

---

## Files Added / Modified

| Path | Description |
|------|-------------|
| `services/watsonx_service.py` | IBM watsonx Orchestrate client (IAM auth, session management, chat) |
| `chat.py` | Flask Blueprint — `POST /chat`, `GET /chat/history`, `POST /chat/reset`, `GET /chat/health` |
| `static/css/chat-widget.css` | Floating widget styles (matches WatsonMart theme, dark-mode ready) |
| `static/js/chat-widget.js` | Widget logic — open/close, send/receive, history restore, quick replies |
| `.env.example` | Template for all required environment variables |
| `config.py` | Added `WATSONX_*` config keys read from environment |
| `app.py` | Registered `chat_bp`, added `load_dotenv()` call |
| `templates/base.html` | Injected chat CSS link, widget JS script tag, agent-name JS global |
| `requirements.txt` | Comment noting which packages already cover watsonx needs |

---

## Quick Start

### 1. Copy `.env.example` → `.env`

```bash
cp .env.example .env
```

### 2. Fill in your IBM credentials

Open `.env` and set:

```dotenv
WATSONX_API_KEY=<your IBM Cloud API key>
WATSONX_API_URL=https://api.us-south.assistant.watson.cloud.ibm.com
WATSONX_AGENT_ID=<your assistant/agent ID>
WATSONX_AGENT_NAME=Leo_Agent
WATSONX_PROJECT_ID=<optional>
```

#### Where to find these values

| Variable | Location |
|----------|----------|
| `WATSONX_API_KEY` | [IBM Cloud → IAM → API Keys](https://cloud.ibm.com/iam/apikeys) |
| `WATSONX_API_URL` | watsonx Orchestrate → Settings → API Details → Service URL |
| `WATSONX_AGENT_ID` | watsonx Orchestrate → Settings → API Details → Assistant ID |
| `WATSONX_PROJECT_ID` | IBM Cloud → Resource list → Watson Assistant instance → Credentials (optional) |

### 3. Install dependencies (already covered by existing requirements)

```bash
pip install -r requirements.txt
```

> `requests` and `python-dotenv` are already in `requirements.txt` and are the only new runtime dependencies used by the chat feature.

### 4. Run the server

```bash
python app.py
```

Visit `http://localhost:5000` — you will see the **Leo** chat button in the bottom-right corner of every page.

---

## API Endpoints

All endpoints are under the `chat_bp` blueprint (prefix `/chat`).

### `POST /chat`

Send a user message to Leo_Agent.

**Request**
```json
{ "message": "Show me laptops" }
```

**Response (success)**
```json
{
  "success": true,
  "reply":   "Here are our latest laptops…",
  "session_id": "abc123",
  "intent":  "product_search",
  "ts":      "2025-01-01T12:00:00Z"
}
```

**Response (error / unconfigured)**
```json
{
  "success": false,
  "reply":   "Leo is not fully configured yet…"
}
```

---

### `GET /chat/history`

Return the in-session chat history (up to 100 messages).

```json
{
  "success": true,
  "history": [
    { "role": "user",      "text": "Show me laptops", "ts": "…" },
    { "role": "assistant", "text": "Here are…",       "ts": "…" }
  ]
}
```

---

### `POST /chat/reset`

Clear the current conversation and start fresh.

```json
{ "success": true, "message": "Conversation reset." }
```

---

### `GET /chat/health`

Connectivity check — verifies credentials are set and IBM IAM is reachable.

```json
{
  "success":    true,
  "configured": true,
  "agent_name": "Leo_Agent",
  "issues":     []
}
```

---

## AI Behaviour — Natural Language → REST API Mapping

Leo_Agent uses IBM watsonx Orchestrate's built-in NLU to classify intent and invoke the appropriate WatsonMart REST API.

| User says | Resolved intent | WatsonMart API called |
|-----------|----------------|----------------------|
| "Show me laptops" | `product_search` | `GET /api/products/search?q=laptops` |
| "Browse electronics" | `browse_category` | `GET /api/products/category/electronics` |
| "Show product details for item 5" | `product_detail` | `GET /api/products/5` |
| "Add the Lenovo laptop to my cart" | `add_to_cart` | `POST /api/cart/add` |
| "Remove headphones from my cart" | `remove_from_cart` | `DELETE /api/cart/remove/<id>` |
| "What's in my cart?" | `view_cart` | `GET /api/cart` |
| "Update quantity to 3" | `update_cart` | `POST /api/cart/update` |
| "Clear my cart" | `clear_cart` | `DELETE /api/cart/clear` |
| "Place my order" | `place_order` | `POST /api/orders` |
| "Show my orders" | `list_orders` | `GET /api/orders` |
| "Track my last order" | `track_order` | `GET /api/orders/<id>` |
| "Log me in" | `login` | `POST /api/login` |
| "Show my profile" | `view_profile` | `GET /api/profile` |
| "Recommend wireless earbuds" | `recommend` | `GET /api/products/search?q=wireless+earbuds` |

> **Note:** The agent must be trained in IBM watsonx Orchestrate with the WatsonMart REST API defined as a skill/tool. Import `WatsonMart_API.postman_collection.json` (already in the project root) into watsonx Orchestrate to register all endpoints automatically.

---

## Configuration the Agent in watsonx Orchestrate

1. Open **IBM watsonx Orchestrate** and create (or open) an agent named `Leo_Agent`.
2. Go to **Tools** → **Add tool** → **Import from OpenAPI / Postman** and upload `api/openapi.yaml` or `WatsonMart_API.postman_collection.json`.
3. Set the **Base URL** to your deployed WatsonMart server (e.g. `https://yourdomain.com`).
4. Add authentication: **API key** header `Authorization: Bearer <jwt>` — or configure OAuth2 if needed.
5. Map intents to tools so Leo knows which REST call to make for each user request.
6. Copy the **Assistant ID** and **Service URL** into your `.env` file.

---

## Environment Variables Reference

| Variable | Required | Description |
|----------|----------|-------------|
| `WATSONX_API_KEY` | ✅ | IBM Cloud API key (never expose to browser) |
| `WATSONX_API_URL` | ✅ | watsonx Orchestrate base URL (region-specific) |
| `WATSONX_AGENT_ID` | ✅ | Assistant / Agent ID from watsonx Orchestrate |
| `WATSONX_AGENT_NAME` | ❌ | Display name shown in the widget header (default: `Leo_Agent`) |
| `WATSONX_PROJECT_ID` | ❌ | IBM Cloud project ID (only needed for wx.ai projects) |
| `FLASK_SECRET_KEY` | ✅ | Flask session signing key — must be long and random |
| `DATABASE_URL` | ❌ | SQLAlchemy URI (default: SQLite) |

---

## Customisation

### Change the widget accent colour

The widget uses the same `--primary: #6366f1` CSS variable as the rest of WatsonMart.
To change it, edit `static/css/chat-widget.css` and update the colour values in the `:root` variables or the gradient declarations.

### Add more quick-reply chips

Edit `static/js/chat-widget.js`, find the `QUICK_REPLIES` array at the top, and add your own entries:

```js
const QUICK_REPLIES = [
  '🛍️ Show me products',
  '🔍 Search laptops',
  // add your own …
];
```

### Disable the widget on specific pages

Add `{% block extra_js %}{% endblock %}` overrides in the specific template and do not call the widget script, **or** add a page-specific CSS rule:

```css
/* Hide the widget on the checkout page */
body.checkout-page #watsonx-chat-widget { display: none; }
```

---

## Security Notes

- API key and watsonx credentials are **never** sent to the browser.
- All watsonx API calls are made **server-side** from `services/watsonx_service.py`.
- The `/chat` endpoint is CSRF-exempt because it uses JSON body (no form), but it is still protected by Flask's session (`SECRET_KEY`).
- Chat history is stored in the Flask server-side session (signed cookie) — not in `localStorage`.
- Inputs are HTML-escaped in the browser before display to prevent XSS.

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Widget does not appear | Check browser console for 404 on `chat-widget.css` / `chat-widget.js` |
| "Leo is not fully configured" | Set `WATSONX_API_KEY`, `WATSONX_API_URL`, `WATSONX_AGENT_ID` in `.env` and restart |
| "Authentication failed" | Verify `WATSONX_API_KEY` is valid and not expired |
| "Agent not found (404)" | Check `WATSONX_AGENT_ID` matches the Assistant ID in watsonx Orchestrate |
| "Could not connect" | Verify `WATSONX_API_URL` region matches your IBM Cloud region |
| `GET /chat/health` returns `configured: false` | Check `issues` array in the response for specific missing variables |

---

*WatsonMart AI Chat Widget — IBM watsonx Orchestrate Integration*
