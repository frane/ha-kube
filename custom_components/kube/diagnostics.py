"""Diagnostics for a KUBE gate (secrets redacted)."""
from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.core import HomeAssistant

from kubegate import __version__ as KUBEGATE_VERSION

from . import KubeConfigEntry
from .const import (
    CONF_EMAIL, CONF_ESP_AUTH_ID, CONF_GATE_PEM, CONF_KEY_P, CONF_KEY_Q,
    CONF_PASSKEY, CONF_REFRESH_TOKEN,
)

TO_REDACT = {CONF_PASSKEY, CONF_REFRESH_TOKEN, CONF_KEY_P, CONF_KEY_Q,
             CONF_GATE_PEM, CONF_ESP_AUTH_ID, CONF_EMAIL}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: KubeConfigEntry
) -> dict[str, Any]:
    c = entry.runtime_data
    pk = entry.data.get(CONF_PASSKEY, "")
    return {
        "lib_version": KUBEGATE_VERSION,
        "entry": async_redact_data(dict(entry.data), TO_REDACT),
        "options": dict(entry.options),
        "passkey_format": "missing" if not pk else ("cloud-encoded" if ":" in pk else f"plain({len(pk)})"),
        "last_transport": c.last_transport,
        "ble_auth_ok": c.last_auth_ok,
        "status": c.data,
    }
