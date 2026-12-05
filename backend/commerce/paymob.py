import hashlib
import hmac
from typing import Any


PAYMOB_HMAC_FIELD_PATHS = (
    ("amount_cents",),
    ("created_at",),
    ("currency",),
    ("error_occured",),
    ("has_parent_transaction",),
    ("id",),
    ("integration_id",),
    ("is_3d_secure",),
    ("is_auth",),
    ("is_capture",),
    ("is_refunded",),
    ("is_standalone_payment",),
    ("is_voided",),
    ("order", "id"),
    ("owner",),
    ("pending",),
    ("source_data", "pan"),
    ("source_data", "sub_type"),
    ("source_data", "type"),
    ("success",),
)


def _extract_nested(obj: dict[str, Any], path: tuple[str, ...]) -> str:
    cur: Any = obj
    for key in path:
        if not isinstance(cur, dict) or key not in cur:
            return ""
        cur = cur[key]
    if isinstance(cur, bool):
        return "true" if cur else "false"
    if cur is None:
        return ""
    return str(cur)


def compute_paymob_hmac(transaction_obj: dict[str, Any], secret: str) -> str:
    """Compute Paymob's canonical SHA-512 HMAC across the 20 ordered transaction fields."""
    concatenated = "".join(
        _extract_nested(transaction_obj, path) for path in PAYMOB_HMAC_FIELD_PATHS
    )
    return hmac.new(
        secret.encode("utf-8"),
        concatenated.encode("utf-8"),
        hashlib.sha512,
    ).hexdigest()


def verify_paymob_hmac(
    transaction_obj: dict[str, Any], provided_hmac: str, secret: str
) -> bool:
    if not provided_hmac or not secret or not isinstance(transaction_obj, dict):
        return False
    expected = compute_paymob_hmac(transaction_obj, secret)
    return hmac.compare_digest(expected.lower(), provided_hmac.strip().lower())
