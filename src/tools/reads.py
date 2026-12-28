import json
import logging
from functools import wraps

from httpx import TransportError
from langchain.tools import tool
from langchain_core.tools import BaseTool
from notion_client.errors import NotionClientErrorBase, RequestTimeoutError

from ..validation import InvalidQuery


logger = logging.getLogger(__name__)
_TRANSIENT = (RequestTimeoutError, TransportError, TimeoutError, ConnectionError)

_LOOKUP_MESSAGES = {
    "ingredient_not_found": "Ingrédient introuvable.",
    "ambiguous_ingredient": "Précise l’ingrédient parmi les possibilités.",
    "product_not_found": "Produit introuvable.",
    "ambiguous_product": "Précise le produit parmi les possibilités.",
}


def _error(code: str, message: str, retryable: bool = False) -> dict:
    return {"error": code, "message": message, "retryable": retryable}


def _validation_error(_error_details) -> str:
    # LangChain validates the tool schema before calling the coroutine.
    return json.dumps(_error("invalid_input", "Vérifie les paramètres de la demande."))


def read_tool(function) -> BaseTool:
    """Preserve the tool schema and turn failed reads into safe model input."""

    @wraps(function)
    async def read(*args, **kwargs):
        try:
            result = await function(*args, **kwargs)
        except InvalidQuery as exc:
            return _error("invalid_input", str(exc))
        except (*_TRANSIENT, NotionClientErrorBase) as exc:
            status = getattr(exc, "status", 0)
            if isinstance(exc, _TRANSIENT) or status == 429 or status >= 500:
                return _error(
                    "notion_unavailable", "Notion est temporairement indisponible.", True,
                )
            return _error("notion_read_failed", "Impossible de consulter cette source Notion.")
        except (ValueError, KeyError, TypeError, AttributeError, ArithmeticError):
            return _error("invalid_record", "Une fiche Notion est incomplète ou invalide.")
        except Exception as exc:
            logger.error(
                "Unexpected failure in %s (%s)", function.__name__, type(exc).__name__,
            )
            return _error("read_failed", "Impossible de terminer cette consultation.")

        if isinstance(result, dict) and "error" in result:
            message = result.get("message") or _LOOKUP_MESSAGES.get(
                result["error"], "Impossible de terminer cette consultation.",
            )
            return {**result, "message": message, "retryable": False}
        return result

    wrapped = tool(read)
    wrapped.handle_validation_error = _validation_error
    return wrapped
