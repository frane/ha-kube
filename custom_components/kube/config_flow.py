"""Config flow for KUBE Gate — Bluetooth discovery + account + manual, de-duplicated."""
from __future__ import annotations

import asyncio
import json
import logging
from typing import Any

import voluptuous as vol
from homeassistant.components import bluetooth
from homeassistant.components.bluetooth import BluetoothServiceInfoBleak
from homeassistant.core import callback
from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.device_registry import format_mac
from homeassistant.helpers.system_info import async_get_system_info
from homeassistant.helpers.selector import (
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    SelectOptionDict,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from kubegate import __version__ as KUBEGATE_VERSION
from kubegate.ble import probe
from kubegate.cloud import AuthError, CloudError, KubeCloud, KubeGate
from kubegate.vendors import VENDORS, DEFAULT_VENDOR

from .const import (
    CONF_EMAIL, CONF_ESP_AUTH_ID, CONF_GATE_PEM, CONF_INSTALLATION_ID,
    CONF_KEY_P, CONF_KEY_Q, CONF_MAC, CONF_NAME, CONF_PASSKEY, CONF_REFRESH_TOKEN,
    CONF_SCAN_INTERVAL, CONF_SERIAL, CONF_VENDOR, DEFAULT_SCAN_INTERVAL,
    MAX_SCAN_INTERVAL, MIN_SCAN_INTERVAL, DOMAIN,
)

GUIDE_URL = "https://github.com/frane/ha-kube/blob/main/docs/sign-in-google-apple.md"

_LOGGER = logging.getLogger(__name__)

_VENDOR_OPTIONS = [SelectOptionDict(value=k, label=v.name) for k, v in VENDORS.items()]

# Masked input for credential-like fields (passkey, password, refresh token).
_SECRET = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))


def _norm_passkey(raw: str) -> str:
    raw = raw.strip()
    return raw.zfill(16) if raw.isdigit() and len(raw) < 16 else raw


def _mask_name(name: str | None) -> str:
    """Module family + last 4 characters of a BLE name ("KUBEXX ...3344")."""
    family, _, rest = (name or "").partition(" ")
    return f"{family} ...{rest[-4:]}" if rest else family


def _hex(mac: str) -> str:
    """Strip separators, uppercase — for suffix matching (account gives a short MAC)."""
    return (mac or "").upper().replace(":", "").replace("-", "").replace(" ", "")


class KubeConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> "KubeOptionsFlow":
        return KubeOptionsFlow(config_entry)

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

    # ---- report for bug reports when account setup does not find a usable gate ----
    async def _host_report(self) -> dict[str, Any]:
        """What Home Assistant runs on and which Bluetooth adapters it has."""
        info = await async_get_system_info(self.hass)
        keep = ("version", "installation_type", "os_name", "os_version", "arch", "board",
                "chassis", "docker", "virtualenv", "python_version")
        out: dict[str, Any] = {k: info[k] for k in keep if info.get(k) not in (None, "")}
        try:
            from bluetooth_adapters import get_adapters

            adapters = get_adapters()
            await adapters.refresh()
            out["bluetooth_adapters"] = [
                {k: a.get(k) for k in ("manufacturer", "product", "adapter_type", "hw_version", "sw_version",
                                       "passive_scan", "connection_slots") if a.get(k) is not None}
                for a in adapters.adapters.values()
            ]
        except Exception as err:  # noqa: BLE001
            out["bluetooth_adapters"] = f"error: {type(err).__name__}"
        try:
            out["connectable_scanners"] = bluetooth.async_scanner_count(self.hass, connectable=True)
        except Exception:  # noqa: BLE001
            pass
        return out

    async def _bluetooth_report(self) -> list[dict[str, Any]]:
        """KUBE modules in Bluetooth range; a read-only GATT look at the nearest one."""
        modules = [
            si for si in bluetooth.async_discovered_service_info(self.hass, connectable=True)
            if (si.name or "").upper().startswith("KUBE")
            or (self._discovered_mac and format_mac(si.address) == self._discovered_mac)
        ]
        modules.sort(key=lambda si: si.rssi if si.rssi is not None else -999, reverse=True)
        out: list[dict[str, Any]] = []
        for index, si in enumerate(modules[:3]):
            entry: dict[str, Any] = {
                "name": _mask_name(si.name), "rssi": si.rssi,
                "service_uuids": list(si.service_uuids or []),
                "manufacturer_ids": sorted(si.manufacturer_data or {}),
            }
            try:  # local adapter or a Bluetooth proxy?
                scanner = bluetooth.async_scanner_by_source(self.hass, si.source)
                entry["seen_by"] = type(scanner).__name__ if scanner else None
            except Exception:  # noqa: BLE001
                pass
            if index == 0:
                try:
                    entry["gatt"] = await asyncio.wait_for(probe(si.device), 40)
                except Exception as err:  # noqa: BLE001
                    entry["gatt"] = {"error": type(err).__name__}
            out.append(entry)
        return out

    async def _log_setup_report(self, cloud: KubeCloud, email: str, reason: str) -> None:
        """Write what a failed account setup saw to the log. Never raises."""
        report: dict[str, Any] = {"reason": reason, "kubegate": KUBEGATE_VERSION,
                                  "brand": self._vendor}
        try:
            report["account"] = await cloud.account_report(email)
        except Exception as err:  # noqa: BLE001
            report["account"] = f"error: {type(err).__name__}"
        try:
            report["host"] = await self._host_report()
        except Exception as err:  # noqa: BLE001
            report["host"] = f"error: {type(err).__name__}"
        try:
            report["bluetooth"] = await self._bluetooth_report()
        except Exception as err:  # noqa: BLE001
            report["bluetooth"] = f"error: {type(err).__name__}"
        _LOGGER.warning(
            "KUBE setup report (contains no e-mail address, key, passkey or name; "
            "safe to attach to an issue): %s", json.dumps(report, default=str))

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
            vol.Required(CONF_PASSKEY): _SECRET,
            vol.Optional(CONF_NAME): str,
        })
        return self.async_show_form(step_id="manual", data_schema=schema)

    # ---- account login: choose method, then the matching fields ----
    async def async_step_account(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return self.async_show_menu(
            step_id="account",
            menu_options=["account_password", "account_token"],
        )

    async def async_step_account_password(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            res = await self._auth_and_discover(
                user_input[CONF_EMAIL].strip(), user_input["password"], "", errors)
            if res is not None:
                return res
        schema = vol.Schema({
            vol.Required(CONF_EMAIL): str,
            vol.Required("password"): _SECRET,
        })
        return self.async_show_form(step_id="account_password", data_schema=schema, errors=errors)

    async def async_step_account_token(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            res = await self._auth_and_discover(
                user_input[CONF_EMAIL].strip(), "", user_input[CONF_REFRESH_TOKEN].strip(), errors)
            if res is not None:
                return res
        schema = vol.Schema({
            vol.Required(CONF_EMAIL): str,
            vol.Required(CONF_REFRESH_TOKEN): _SECRET,
        })
        return self.async_show_form(
            step_id="account_token", data_schema=schema, errors=errors,
            description_placeholders={"guide": GUIDE_URL})

    async def _auth_and_discover(self, email: str, password: str, token: str, errors: dict):
        """Authenticate and discover gates. Returns a flow result, or None on error."""
        session = async_get_clientsession(self.hass)
        cloud = KubeCloud(self._vendor, session)
        try:
            if token:
                await cloud.auth.from_refresh_token(token)
            else:
                await cloud.auth.sign_in_password(email, password)
            if cloud.auth.creds:
                self._refresh_token = cloud.auth.creds.refresh_token
            self._gates = await cloud.discover(email) if email else []
        except AuthError:
            errors["base"] = "auth"
            return None
        except CloudError as err:
            _LOGGER.warning("%s account lookup was refused by the vendor cloud: %s",
                            VENDORS[self._vendor].name, err)
            await self._log_setup_report(cloud, email, "cloud_error")
            errors["base"] = "cloud_error"
            return None
        except Exception:  # noqa: BLE001
            _LOGGER.exception("Unexpected error during %s account discovery", VENDORS[self._vendor].name)
            errors["base"] = "unknown"
            return None
        if not self._gates:
            await self._log_setup_report(cloud, email, "no_gates")
            errors["base"] = "no_gates"
            return None
        # An installation without a passkey and without cloud relay data is a
        # module layout this integration cannot drive yet; do not create a dead entry.
        usable = [g for g in self._gates if g.passkey or (g.gate_pem and g.esp_auth_id)]
        if not usable:
            _LOGGER.warning("Found %d installation(s) on the %s account, but none in a known layout",
                            len(self._gates), VENDORS[self._vendor].name)
            await self._log_setup_report(cloud, email, "unsupported_gate")
            errors["base"] = "unsupported_gate"
            return None
        self._gates = usable
        if self._discovered_mac:
            match = next((g for g in self._gates
                          if _hex(g.mac) and _hex(self._discovered_mac).endswith(_hex(g.mac))), None)
            return await self._create_from_gate(match or self._gates[0])
        if len(self._gates) == 1:
            return await self._create_from_gate(self._gates[0])
        return await self.async_step_pick_gate()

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
                CONF_PASSKEY: gate.passkey,
                CONF_INSTALLATION_ID: gate.installation_id,
                CONF_KEY_P: gate.key_p, CONF_KEY_Q: gate.key_q,
                CONF_GATE_PEM: gate.gate_pem, CONF_ESP_AUTH_ID: gate.esp_auth_id,
                CONF_EMAIL: gate.owner_email, CONF_REFRESH_TOKEN: self._refresh_token,
                CONF_NAME: gate.name,
            },
        )


class KubeOptionsFlow(OptionsFlow):
    """Options: how often to poll the gate for status over BLE."""

    def __init__(self, config_entry: ConfigEntry) -> None:
        self._entry = config_entry

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        current = self._entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
        schema = vol.Schema({
            vol.Optional(CONF_SCAN_INTERVAL, default=current): NumberSelector(
                NumberSelectorConfig(
                    min=MIN_SCAN_INTERVAL, max=MAX_SCAN_INTERVAL, step=5,
                    unit_of_measurement="s", mode=NumberSelectorMode.BOX,
                )
            ),
        })
        return self.async_show_form(
            step_id="init", data_schema=schema,
            description_placeholders={"default": str(DEFAULT_SCAN_INTERVAL)},
        )
