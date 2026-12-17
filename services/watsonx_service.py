"""
WatsonMart — IBM watsonx Orchestrate Service
Handles authentication and chat communication with the Leo_Agent.

Environment variables (loaded from .env via python-dotenv):
    WATSONX_API_KEY        – IBM Cloud API key
    WATSONX_API_URL        – watsonx Orchestrate base URL
                             (e.g. https://api.us-south.assistant.watson.cloud.ibm.com)
    WATSONX_AGENT_ID       – Numeric / UUID assistant ID for Leo_Agent
    WATSONX_PROJECT_ID     – IBM Cloud project / instance ID (optional, for wx.ai)
    WATSONX_AGENT_NAME     – Human-readable agent name (default: Leo_Agent)
"""

import logging
import os
import time
from typing import Optional

import requests
from dotenv import load_dotenv

# ── Load .env on import ────────────────────────────────────────────────────────
load_dotenv()

logger = logging.getLogger("watsonmart.chat")

# ── Config ──────────────────────────────────────────────────────────────────────

WATSONX_API_KEY    = os.environ.get("WATSONX_API_KEY", "")
WATSONX_API_URL    = os.environ.get("WATSONX_API_URL", "").rstrip("/")
WATSONX_AGENT_ID   = os.environ.get("WATSONX_AGENT_ID", "")
WATSONX_PROJECT_ID = os.environ.get("WATSONX_PROJECT_ID", "")
WATSONX_AGENT_NAME = os.environ.get("WATSONX_AGENT_NAME", "Leo_Agent")

# IBM IAM token endpoint
IBM_IAM_TOKEN_URL  = "https://iam.cloud.ibm.com/identity/token"

# Token cache (module-level so it persists across requests within one process)
_token_cache: dict = {
    "access_token": None,
    "expires_at":   0.0,   # Unix timestamp
}

# Request timeout in seconds
REQUEST_TIMEOUT = 30


# ── IAM Authentication ─────────────────────────────────────────────────────────

def _get_iam_token() -> str:
    """
    Return a valid IBM IAM Bearer token, refreshing from IBM IAM if expired.

    Raises:
        WatsonxAuthError  – when credentials are missing or IAM returns an error.
    """
    # Serve from cache if still valid (with 60-second safety margin)
    if _token_cache["access_token"] and time.time() < (_token_cache["expires_at"] - 60):
        return _token_cache["access_token"]

    if not WATSONX_API_KEY:
        raise WatsonxAuthError(
            "WATSONX_API_KEY is not set. Please configure your .env file."
        )

    logger.info("IAM_TOKEN_REFRESH requesting new token")

    try:
        resp = requests.post(
            IBM_IAM_TOKEN_URL,
            data={
                "grant_type": "urn:ibm:params:oauth:grant-type:apikey",
                "apikey":     WATSONX_API_KEY,
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=REQUEST_TIMEOUT,
        )
        resp.raise_for_status()
    except requests.exceptions.Timeout:
        raise WatsonxAuthError("IBM IAM token request timed out.")
    except requests.exceptions.ConnectionError as exc:
        raise WatsonxAuthError(f"Could not connect to IBM IAM: {exc}")
    except requests.exceptions.HTTPError as exc:
        body = ""
        try:
            body = exc.response.json().get("errorMessage", exc.response.text)
        except Exception:
            pass
        raise WatsonxAuthError(f"IBM IAM returned an error: {body or exc}")

    data = resp.json()
    token       = data["access_token"]
    expires_in  = int(data.get("expires_in", 3600))   # seconds; default 1 h

    _token_cache["access_token"] = token
    _token_cache["expires_at"]   = time.time() + expires_in

    logger.info("IAM_TOKEN_REFRESH success expires_in=%s", expires_in)
    return token


# ── Session management ─────────────────────────────────────────────────────────

def create_session() -> Optional[str]:
    """
    Create a new watsonx Orchestrate conversation session.

    Returns:
        session_id (str) or None on failure.

    Raises:
        WatsonxAuthError   – auth problems
        WatsonxServiceError – API problems
    """
    if not WATSONX_API_URL or not WATSONX_AGENT_ID:
        raise WatsonxConfigError(
            "WATSONX_API_URL and WATSONX_AGENT_ID must be set in .env"
        )

    token = _get_iam_token()
    url   = f"{WATSONX_API_URL}/v2/assistants/{WATSONX_AGENT_ID}/sessions"
    params = {}
    if WATSONX_PROJECT_ID:
        params["project_id"] = WATSONX_PROJECT_ID

    try:
        resp = requests.post(
            url,
            json={},
            params=params,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type":  "application/json",
            },
            timeout=REQUEST_TIMEOUT,
        )
        resp.raise_for_status()
    except requests.exceptions.Timeout:
        raise WatsonxServiceError("Session creation timed out.")
    except requests.exceptions.ConnectionError as exc:
        raise WatsonxServiceError(f"Could not connect to watsonx Orchestrate: {exc}")
    except requests.exceptions.HTTPError as exc:
        _handle_http_error(exc, "create_session")

    session_id = resp.json().get("session_id")
    logger.info("SESSION_CREATED session_id=%s", session_id)
    return session_id


# ── Chat ───────────────────────────────────────────────────────────────────────

def send_message(
    user_message: str,
    session_id:   Optional[str] = None,
    context:      Optional[dict] = None,
) -> dict:
    """
    Send a message to Leo_Agent and return the structured response.

    Args:
        user_message: The text sent by the end user.
        session_id:   An existing session ID; a new one is created if None.
        context:      Optional context dict to pass to the assistant.

    Returns:
        {
            "success":    bool,
            "reply":      str,           # AI text response
            "session_id": str,           # use for follow-up turns
            "intent":     str | None,    # top-ranked intent if present
            "actions":    list[dict],    # API actions to execute (if any)
            "raw":        dict,          # full watsonx response payload
        }

    Raises:
        WatsonxConfigError  – missing env variables
        WatsonxAuthError    – IAM auth failure
        WatsonxServiceError – network / API error
    """
    if not user_message or not user_message.strip():
        return _error_reply("Please type a message.", session_id)

    if not WATSONX_API_URL or not WATSONX_AGENT_ID:
        raise WatsonxConfigError(
            "WATSONX_API_URL and WATSONX_AGENT_ID must be set in .env"
        )

    # Create a session if we don't have one
    if not session_id:
        try:
            session_id = create_session()
        except Exception as exc:
            logger.exception("SEND_MESSAGE session_creation_failed err=%s", exc)
            raise

    token = _get_iam_token()
    url   = (
        f"{WATSONX_API_URL}/v2/assistants/{WATSONX_AGENT_ID}"
        f"/sessions/{session_id}/message"
    )
    params = {}
    if WATSONX_PROJECT_ID:
        params["project_id"] = WATSONX_PROJECT_ID

    body: dict = {
        "input": {
            "message_type": "text",
            "text":         user_message.strip(),
        }
    }
    if context:
        body["context"] = context

    logger.info(
        "SEND_MESSAGE session_id=%s message_len=%s",
        session_id, len(user_message),
    )

    try:
        resp = requests.post(
            url,
            json=body,
            params=params,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type":  "application/json",
            },
            timeout=REQUEST_TIMEOUT,
        )
        resp.raise_for_status()
    except requests.exceptions.Timeout:
        raise WatsonxServiceError("watsonx Orchestrate request timed out.")
    except requests.exceptions.ConnectionError as exc:
        raise WatsonxServiceError(f"Could not connect to watsonx Orchestrate: {exc}")
    except requests.exceptions.HTTPError as exc:
        _handle_http_error(exc, "send_message")

    data  = resp.json()
    reply = _extract_reply_text(data)

    # Extract top intent (v2 API shape)
    intent = None
    try:
        intents = data["output"].get("intents", [])
        if intents:
            intent = intents[0].get("intent")
    except (KeyError, TypeError, IndexError):
        pass

    # Extract any custom actions / extensions the agent wants to invoke
    actions = _extract_actions(data)

    logger.info(
        "RECV_MESSAGE session_id=%s reply_len=%s intent=%s actions=%s",
        session_id, len(reply), intent, len(actions),
    )

    return {
        "success":    True,
        "reply":      reply,
        "session_id": session_id,
        "intent":     intent,
        "actions":    actions,
        "raw":        data,
    }


# ── Response parsing helpers ──────────────────────────────────────────────────

def _extract_reply_text(data: dict) -> str:
    """
    Extract the first generic/text response from the watsonx v2 output.
    Falls back to a friendly default if parsing fails.
    """
    try:
        responses = data["output"].get("generic", [])
        texts = [
            r.get("text", "")
            for r in responses
            if r.get("response_type") == "text"
        ]
        combined = " ".join(t.strip() for t in texts if t.strip())
        return combined or "I'm here to help! Could you please rephrase that?"
    except (KeyError, TypeError):
        return "I'm here to help! Could you please rephrase that?"


def _extract_actions(data: dict) -> list:
    """
    Extract any 'user_defined' or 'search' actions from the response.
    Returns an empty list if none are present.
    """
    actions = []
    try:
        for item in data["output"].get("generic", []):
            rtype = item.get("response_type", "")
            if rtype in ("user_defined", "search", "connect_to_agent"):
                actions.append(item)
    except (KeyError, TypeError):
        pass
    return actions


def _error_reply(message: str, session_id: Optional[str]) -> dict:
    return {
        "success":    False,
        "reply":      message,
        "session_id": session_id,
        "intent":     None,
        "actions":    [],
        "raw":        {},
    }


def _handle_http_error(exc: requests.exceptions.HTTPError, context: str):
    """Translate HTTPError into WatsonxServiceError with a useful message."""
    status = exc.response.status_code if exc.response is not None else "?"
    body   = ""
    try:
        body = exc.response.json().get("error", exc.response.text)
    except Exception:
        pass

    logger.error(
        "WATSONX_HTTP_ERROR context=%s status=%s body=%s",
        context, status, body,
    )

    if status == 401:
        raise WatsonxAuthError(
            "Authentication failed — check WATSONX_API_KEY and WATSONX_AGENT_ID."
        )
    if status == 404:
        raise WatsonxConfigError(
            f"Agent not found (404). Verify WATSONX_AGENT_ID='{WATSONX_AGENT_ID}' "
            "and WATSONX_API_URL."
        )
    raise WatsonxServiceError(
        f"watsonx Orchestrate returned HTTP {status}: {body or str(exc)}"
    )


# ── Custom exceptions ─────────────────────────────────────────────────────────

class WatsonxBaseError(Exception):
    """Base class for all watsonx service errors."""


class WatsonxAuthError(WatsonxBaseError):
    """IAM authentication failure."""


class WatsonxConfigError(WatsonxBaseError):
    """Missing or invalid configuration."""


class WatsonxServiceError(WatsonxBaseError):
    """Network or API error from watsonx Orchestrate."""


# ── Connectivity check ─────────────────────────────────────────────────────────

def check_connectivity() -> dict:
    """
    Quick health-check: verify credentials are set and IAM is reachable.

    Returns a dict suitable for the /chat/health endpoint.
    """
    issues = []

    if not WATSONX_API_KEY:
        issues.append("WATSONX_API_KEY is not set.")
    if not WATSONX_API_URL:
        issues.append("WATSONX_API_URL is not set.")
    if not WATSONX_AGENT_ID:
        issues.append("WATSONX_AGENT_ID is not set.")

    if issues:
        return {
            "configured": False,
            "issues":     issues,
            "agent_name": WATSONX_AGENT_NAME,
        }

    # Try to get an IAM token (validates the API key)
    try:
        _get_iam_token()
        return {
            "configured": True,
            "issues":     [],
            "agent_name": WATSONX_AGENT_NAME,
        }
    except WatsonxAuthError as exc:
        return {
            "configured": False,
            "issues":     [str(exc)],
            "agent_name": WATSONX_AGENT_NAME,
        }
    except WatsonxServiceError as exc:
        return {
            "configured": False,
            "issues":     [str(exc)],
            "agent_name": WATSONX_AGENT_NAME,
        }
