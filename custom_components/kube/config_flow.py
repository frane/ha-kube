"""Config flow for KUBE Gate — Bluetooth discovery + account + manual, de-duplicated."""
from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.components import bluetooth
from homeassistant.components.bluetooth import BluetoothServiceInfoBleak
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.device_registry import format_mac
from homeassistant.helpers.selector import (
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    SelectOptionDict,
)

from kubegate.cloud import AuthError, KubeCloud, KubeGate
from kubegate.vendors import VENDORS, DEFAULT_VENDOR

from .const import (
    CONF_EMAIL, CONF_ESP_AUTH_ID, CONF_GATE_PEM, CONF_INSTALLATION_ID,
    CONF_KEY_P, CONF_KEY_Q, CONF_MAC, CONF_NAME, CONF_PASSKEY, CONF_REFRESH_TOKEN,
    CONF_SERIAL, CONF_VENDOR, DOMAIN,
)

_VENDOR_OPTIONS = [SelectOptionDict(value=k, label=v.name) for k, v in VENDORS.items()]


def _norm_passkey(raw: str) -> str:
    raw = raw.strip()
    return raw.zfill(16) if raw.isdigit() and len(raw) < 16 else raw


def _hex(mac: str) -> str:
    """Strip separators, uppercase — for suffix matching (account gives a short MAC)."""
    return (mac or "").upper().replace(":", "").replace("-", "").replace(" ", "")


class KubeConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    def __init__(self) -> None:
        self._vendor = DEFAULT_VENDOR
        self._gates: list[KubeGate] = []
        self._refresh_token = ""
        self._discovered_mac = ""
        self._discovered_name = ""

    # ---- helpers ----
    def _entry_for_mac(self, mac: str):
        """Existing entry whose stored MAC matches `mac` fully or by suffix (account = short MAC)."""
        h = _hex(mac)
        for entry in self._async_current_entries():
            eh = _hex(entry.data.get(CONF_MAC, ""))
            if eh and h and (eh == h or eh.endswith(h) or h.endswith(eh)):
                return entry
        return None

    def _resolve_full_mac(self, partial: str) -> str:
        """Find a connectable BLE device whose address ends with the account's short MAC."""
        ph = _hex(partial)
        if not ph:
            return ""
        for si in bluetooth.async_discovered_service_info(self.hass, connectable=True):
            if _hex(si.address).endswith(ph):
                return si.address
        return ""

    # ---- bluetooth auto-discovery ----
    async def async_step_bluetooth(
        self, discovery_info: BluetoothServiceInfoBleak
    ) -> ConfigFlowResult:
        mac = format_mac(discovery_info.address)
        await self.async_set_unique_id(mac)
        self._abort_if_unique_id_configured()
        if self._entry_for_mac(mac):  # already added via account (short MAC)
            return self.async_abort(reason="already_configured")
        self._discovered_mac = mac
        self._discovered_name = discovery_info.name or "KUBE gate"
        self.context["title_placeholders"] = {"name": self._discovered_name}
        return await self.async_step_user()

    # ---- entry point ----
    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            self._vendor = user_input[CONF_VENDOR]
            if user_input["method"] == "manual":
                return await self.async_step_manual()
            return await self.async_step_account()
        schema = vol.Schema({
            vol.Required(CONF_VENDOR, default=DEFAULT_VENDOR): SelectSelector(
                SelectSelectorConfig(options=_VENDOR_OPTIONS, mode=SelectSelectorMode.DROPDOWN)),
            vol.Required("method", default="account"): SelectSelector(
                SelectSelectorConfig(options=[
                    SelectOptionDict(value="account", label="Sign in (auto-discover gates)"),
                    SelectOptionDict(value="manual", label="Manual (MAC + passkey)"),
                ], mode=SelectSelectorMode.LIST)),
        })
        return self.async_show_form(step_id="user", data_schema=schema)

    # ---- manual (BLE only) ----
    async def async_step_manual(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            mac = format_mac(user_input[CONF_MAC])
            await self.async_set_unique_id(mac, raise_on_progress=False)
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=user_input.get(CONF_NAME) or self._discovered_name or f"{VENDORS[self._vendor].name} gate",
                data={
                    CONF_VENDOR: self._vendor, CONF_MAC: mac,
                    CONF_PASSKEY: _norm_passkey(user_input[CONF_PASSKEY]),
                    CONF_NAME: user_input.get(CONF_NAME, ""),
                },
            )
        schema = vol.Schema({
            vol.Required(CONF_MAC, default=self._discovered_mac or vol.UNDEFINED): str,
            vol.Required(CONF_PASSKEY): str,
            vol.Optional(CONF_NAME): str,
        })
        return self.async_show_form(step_id="manual", data_schema=schema)

    # ---- account login ----
    async def async_step_account(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            session = async_get_clientsession(self.hass)
            cloud = KubeCloud(self._vendor, session)
            email = user_input.get(CONF_EMAIL, "").strip()
            try:
                if user_input.get(CONF_REFRESH_TOKEN):
                    await cloud.auth.from_refresh_token(user_input[CONF_REFRESH_TOKEN].strip())
                else:
                    await cloud.auth.sign_in_password(email, user_input["password"])
                if cloud.auth.creds:
                    self._refresh_token = cloud.auth.creds.refresh_token
                self._gates = await cloud.discover(email) if email else []
            except AuthError:
                errors["base"] = "auth"
            except Exception:  # noqa: BLE001
                errors["base"] = "unknown"
            else:
                if not self._gates:
                    errors["base"] = "no_gates"
                elif self._discovered_mac:
                    match = next((g for g in self._gates
                                  if _hex(g.mac) and _hex(self._discovered_mac).endswith(_hex(g.mac))), None)
                    return await self._create_from_gate(match or self._gates[0])
                elif len(self._gates) == 1:
                    return await self._create_from_gate(self._gates[0])
                else:
                    return await self.async_step_pick_gate()
        schema = vol.Schema({
            vol.Optional(CONF_EMAIL, default=""): str,
            vol.Optional("password", default=""): str,
            vol.Optional(CONF_REFRESH_TOKEN, default=""): str,
        })
        return self.async_show_form(step_id="account", data_schema=schema, errors=errors)

    async def async_step_pick_gate(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            gate = next(g for g in self._gates if g.installation_id == user_input["gate"])
            return await self._create_from_gate(gate)
        options = [SelectOptionDict(value=g.installation_id, label=g.name) for g in self._gates]
        schema = vol.Schema({vol.Required("gate"): SelectSelector(
            SelectSelectorConfig(options=options, mode=SelectSelectorMode.DROPDOWN))})
        return self.async_show_form(step_id="pick_gate", data_schema=schema)

    async def _create_from_gate(self, gate: KubeGate) -> ConfigFlowResult:
        # Firestore only carries a short MAC; resolve the full BLE MAC if the gate
        # is in range, so account + Bluetooth entries de-duplicate and BLE works.
        full = self._discovered_mac or self._resolve_full_mac(gate.mac)
        mac = format_mac(full) if full else format_mac(gate.mac) if gate.mac else ""
        # Prefer the MAC as unique id (matches Bluetooth); fall back to installation id.
        unique = mac if full else (gate.installation_id or mac)
        await self.async_set_unique_id(unique, raise_on_progress=False)
        self._abort_if_unique_id_configured()
        if mac and (existing := self._entry_for_mac(mac)):
            return self.async_abort(reason="already_configured")
        return self.async_create_entry(
            title=gate.name,
            data={
                CONF_VENDOR: gate.vendor_key, CONF_MAC: mac, CONF_SERIAL: gate.serial,
                CONF_INSTALLATION_ID: gate.installation_id,
                CONF_KEY_P: gate.key_p, CONF_KEY_Q: gate.key_q,
                CONF_GATE_PEM: gate.gate_pem, CONF_ESP_AUTH_ID: gate.esp_auth_id,
                CONF_EMAIL: gate.owner_email, CONF_REFRESH_TOKEN: self._refresh_token,
                CONF_NAME: gate.name,
            },
        )
