"""
WatsonMart — AI Chat Blueprint
Provides the floating chat widget backend routes.

Routes:
    POST /chat          – receive a user message, relay to Leo_Agent, return reply
    GET  /chat/history  – retrieve in-session chat history
    GET  /chat/health   – watsonx connectivity probe
    POST /chat/reset    – start a fresh conversation (clear session)
"""

import logging
from datetime import datetime, timezone

from flask import Blueprint, request, jsonify, session

chat_bp = Blueprint("chat", __name__, url_prefix="/chat")
logger  = logging.getLogger("watsonmart.chat")

# Session key used to persist the watsonx session ID across requests
_WX_SESSION_KEY  = "watsonx_session_id"
# Session key used to persist the in-browser chat history (lightweight log)
_HISTORY_SESSION_KEY = "chat_history"


# ── Helpers ───────────────────────────────────────────────────────────────────

def _ts() -> str:
    """Return current UTC time as ISO-8601 string."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _chat_history() -> list:
    """Return the current session's chat history list (creates it if missing)."""
    if _HISTORY_SESSION_KEY not in session:
        session[_HISTORY_SESSION_KEY] = []
    return session[_HISTORY_SESSION_KEY]


def _append_history(role: str, text: str):
    """Append one message to the in-session chat history."""
    history = _chat_history()
    history.append({"role": role, "text": text, "ts": _ts()})
    # Keep at most 100 messages to avoid bloating the cookie
    session[_HISTORY_SESSION_KEY] = history[-100:]
    session.modified = True


# ── POST /chat ────────────────────────────────────────────────────────────────

@chat_bp.route("", methods=["POST"])
def chat():
    """
    Receive a user message and return Leo_Agent's response.

    Request body (JSON):
        message (str, required) – the user's message text

    Response (JSON):
        {
            "success":    bool,
            "reply":      str,
            "session_id": str,
            "intent":     str | null,
            "ts":         str
        }
    """
    body = request.get_json(silent=True)
    if not body:
        return jsonify({
            "success": False,
            "reply":   "Invalid request — please send JSON with a 'message' field.",
        }), 400

    user_message = (body.get("message") or "").strip()
    if not user_message:
        return jsonify({
            "success": False,
            "reply":   "Message cannot be empty.",
        }), 400

    # Retrieve (or create) the watsonx session ID from the Flask session
    wx_session_id = session.get(_WX_SESSION_KEY)

    # Record user message in history
    _append_history("user", user_message)

    # ── Invoke watsonx Orchestrate ─────────────────────────────────────────
    try:
        from services.watsonx_service import (
            send_message,
            WatsonxConfigError,
            WatsonxAuthError,
            WatsonxServiceError,
        )

        result = send_message(
            user_message=user_message,
            session_id=wx_session_id,
        )

        # Persist the session ID for subsequent turns
        if result.get("session_id"):
            session[_WX_SESSION_KEY] = result["session_id"]
            session.modified = True

        reply = result.get("reply", "I'm here to help!")
        _append_history("assistant", reply)

        logger.info(
            "CHAT_OK intent=%s session=%s",
            result.get("intent"), session.get(_WX_SESSION_KEY),
        )

        return jsonify({
            "success":    True,
            "reply":      reply,
            "session_id": result.get("session_id"),
            "intent":     result.get("intent"),
            "ts":         _ts(),
        })

    except WatsonxConfigError as exc:
        logger.error("CHAT_CONFIG_ERROR %s", exc)
        reply = (
            "Leo is not fully configured yet. "
            "Please set the watsonx credentials in the .env file and restart the server."
        )
        _append_history("assistant", reply)
        return jsonify({
            "success": False,
            "reply":   reply,
            "ts":      _ts(),
        }), 503

    except WatsonxAuthError as exc:
        logger.error("CHAT_AUTH_ERROR %s", exc)
        reply = (
            "I'm unable to connect to my AI backend right now (authentication error). "
            "Please check the WATSONX_API_KEY in your .env file."
        )
        _append_history("assistant", reply)
        return jsonify({
            "success": False,
            "reply":   reply,
            "ts":      _ts(),
        }), 503

    except WatsonxServiceError as exc:
        logger.error("CHAT_SERVICE_ERROR %s", exc)
        reply = (
            "I'm having trouble reaching my AI backend right now. "
            "Please try again in a moment."
        )
        _append_history("assistant", reply)
        return jsonify({
            "success": False,
            "reply":   reply,
            "ts":      _ts(),
        }), 503

    except Exception as exc:  # pragma: no cover
        logger.exception("CHAT_UNEXPECTED_ERROR %s", exc)
        reply = "Something went wrong. Please try again."
        _append_history("assistant", reply)
        return jsonify({
            "success": False,
            "reply":   reply,
            "ts":      _ts(),
        }), 500


# ── GET /chat/history ─────────────────────────────────────────────────────────

@chat_bp.route("/history", methods=["GET"])
def chat_history():
    """
    Return the current session's chat history.

    Response (JSON):
        {
            "success": true,
            "history": [ { "role": "user"|"assistant", "text": str, "ts": str }, ... ]
        }
    """
    return jsonify({
        "success": True,
        "history": _chat_history(),
    })


# ── POST /chat/reset ──────────────────────────────────────────────────────────

@chat_bp.route("/reset", methods=["POST"])
def chat_reset():
    """
    Clear the current conversation — starts a fresh session with Leo_Agent.

    Response (JSON):
        { "success": true, "message": "Conversation reset." }
    """
    session.pop(_WX_SESSION_KEY, None)
    session.pop(_HISTORY_SESSION_KEY, None)
    session.modified = True
    logger.info("CHAT_RESET ip=%s", request.remote_addr)
    return jsonify({"success": True, "message": "Conversation reset."})


# ── GET /chat/health ──────────────────────────────────────────────────────────

@chat_bp.route("/health", methods=["GET"])
def chat_health():
    """
    Quick connectivity probe — checks that watsonx credentials are set
    and that IBM IAM is reachable.

    Response (JSON):
        {
            "success":    bool,
            "configured": bool,
            "agent_name": str,
            "issues":     list[str]
        }
    """
    try:
        from services.watsonx_service import check_connectivity
        result = check_connectivity()
        return jsonify({
            "success":    result["configured"],
            "configured": result["configured"],
            "agent_name": result["agent_name"],
            "issues":     result["issues"],
        })
    except Exception as exc:
        logger.exception("CHAT_HEALTH_ERROR %s", exc)
        return jsonify({
            "success":    False,
            "configured": False,
            "agent_name": "Leo_Agent",
            "issues":     [str(exc)],
        }), 500
