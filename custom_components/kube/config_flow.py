"""Config flow for KUBE Gate — local Bluetooth only.

Two onboarding paths, both local (no cloud, no account):
  * provision — enter the secret code printed on the card that came with the
    module. HA writes it as the master key and sets its own passkey (take-over,
    like the official app's first pairing). Recommended for new users.
  * manual — enter an existing passkey (and MAC). Keeps the official app working
    alongside Home Assistant.
"""
from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol
from homeassistant.components import bluetooth
from homeassistant.components.bluetooth import BluetoothServiceInfoBleak
from homeassistant.core import callback
from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.helpers.device_registry import format_mac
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

from kubegate.ble import provision
from kubegate.vendors import VENDORS, DEFAULT_VENDOR

from .const import (
    CONF_MAC, CONF_NAME, CONF_PASSKEY, CONF_SCAN_INTERVAL, CONF_SERIAL,
    CONF_VENDOR, DEFAULT_SCAN_INTERVAL, MAX_SCAN_INTERVAL, MIN_SCAN_INTERVAL, DOMAIN,
)

_LOGGER = logging.getLogger(__name__)

_VENDOR_OPTIONS = [SelectOptionDict(value=k, label=v.name) for k, v in VENDORS.items()]
_SECRET = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))


def _norm_passkey(raw: str) -> str:
    raw = raw.strip()
    return raw.zfill(16) if raw.isdigit() and len(raw) < 16 else raw


def _hex(mac: str) -> str:
    return (mac or "").upper().replace(":", "").replace("-", "").replace(" ", "")


class KubeConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> "KubeOptionsFlow":
        return KubeOptionsFlow(config_entry)

    def __init__(self) -> None:
        self._vendor = DEFAULT_VENDOR
        self._discovered_mac = ""
        self._discovered_name = ""

    # ---- helpers ----
    def _entry_for_mac(self, mac: str):
        h = _hex(mac)
        for entry in self._async_current_entries():
            if h and _hex(entry.data.get(CONF_MAC, "")) == h:
                return entry
        return None

    def _ble_device(self, mac: str):
        return bluetooth.async_ble_device_from_address(self.hass, mac.upper(), connectable=True)

    def _title(self, name: str | None) -> str:
        return name or self._discovered_name or f"{VENDORS[self._vendor].name} gate"

    # ---- bluetooth auto-discovery ----
    async def async_step_bluetooth(
        self, discovery_info: BluetoothServiceInfoBleak
    ) -> ConfigFlowResult:
        mac = format_mac(discovery_info.address)
        await self.async_set_unique_id(mac)
        self._abort_if_unique_id_configured()
        # backup for entries created before unique_id was set / format drift:
        # never re-offer a gate that is already configured with this MAC.
        if self._entry_for_mac(mac):
            return self.async_abort(reason="already_configured")
        self._discovered_mac = mac
        self._discovered_name = discovery_info.name or "KUBE gate"
        self.context["title_placeholders"] = {"name": self._discovered_name}
        return await self.async_step_user()

    # ---- entry point: brand + method ----
    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            self._vendor = user_input[CONF_VENDOR]
            if user_input["method"] == "manual":
                return await self.async_step_manual()
            return await self.async_step_provision()
        schema = vol.Schema({
            vol.Required(CONF_VENDOR, default=self._vendor): SelectSelector(
                SelectSelectorConfig(options=_VENDOR_OPTIONS, mode=SelectSelectorMode.DROPDOWN)),
            vol.Required("method", default="provision"): SelectSelector(
                SelectSelectorConfig(options=[
                    SelectOptionDict(value="provision", label="Set up with the secret code from the card (recommended)"),
                    SelectOptionDict(value="manual", label="I already use the app \u2014 enter the passkey"),
                ], mode=SelectSelectorMode.LIST)),
        })
        return self.async_show_form(step_id="user", data_schema=schema)

    # ---- provision: secret code -> local take-over over BLE ----
    async def async_step_provision(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            mac = format_mac(user_input[CONF_MAC])
            await self.async_set_unique_id(mac, raise_on_progress=False)
            self._abort_if_unique_id_configured()
            if self._entry_for_mac(mac):
                return self.async_abort(reason="already_configured")
            dev = self._ble_device(mac)
            if dev is None:
                errors["base"] = "not_in_range"
            else:
                result = await provision(dev, user_input["secret_code"].strip())
                trace = "\n  ".join(result.get("log", []))
                if result.get("ok"):
                    _LOGGER.info("KUBE provisioning succeeded for %s. Steps:\n  %s", mac, trace)
                    return self.async_create_entry(
                        title=self._title(user_input.get(CONF_NAME)),
                        data={
                            CONF_VENDOR: self._vendor, CONF_MAC: mac,
                            CONF_PASSKEY: result["passkey"],
                            CONF_SERIAL: result.get("serial", ""),
                            CONF_NAME: user_input.get(CONF_NAME, ""),
                        },
                    )
                # Log the full step trace under this integration's logger so the user
                # only needs to enable `custom_components.kube` debug and send it in.
                _LOGGER.error(
                    "KUBE provisioning FAILED for %s: %s\n"
                    "Step trace (copy this for a bug report):\n  %s",
                    mac, result.get("error") or "unknown error", trace,
                )
                errors["base"] = "provision_failed"
        schema = vol.Schema({
            vol.Required(CONF_MAC, default=self._discovered_mac or vol.UNDEFINED): str,
            vol.Required("secret_code"): str,
            vol.Optional(CONF_NAME): str,
        })
        return self.async_show_form(step_id="provision", data_schema=schema, errors=errors)

    # ---- manual: existing passkey (keeps the app working) ----
    async def async_step_manual(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            mac = format_mac(user_input[CONF_MAC])
            await self.async_set_unique_id(mac, raise_on_progress=False)
            self._abort_if_unique_id_configured()
            if self._entry_for_mac(mac):
                return self.async_abort(reason="already_configured")
            return self.async_create_entry(
                title=self._title(user_input.get(CONF_NAME)),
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


    # ---- reconfigure an already-installed gate: user picks re-pair OR passkey ----
    async def async_step_reconfigure(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        return self.async_show_menu(step_id="reconfigure", menu_options=[
            "reconfigure_provision",   # re-pair with the secret code (take-over, new passkey)
            "reconfigure_passkey",     # enter an existing/known passkey
        ])

    async def async_step_reconfigure_provision(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            mac = entry.data[CONF_MAC]
            dev = self._ble_device(mac)
            if dev is None:
                errors["base"] = "not_in_range"
            else:
                result = await provision(dev, user_input["secret_code"].strip())
                trace = "\n  ".join(result.get("log", []))
                if result.get("ok"):
                    _LOGGER.info("KUBE re-provision succeeded for %s. Steps:\n  %s", mac, trace)
                    return self.async_update_reload_and_abort(entry, data={
                        **entry.data,
                        CONF_PASSKEY: result["passkey"],
                        CONF_SERIAL: result.get("serial", entry.data.get(CONF_SERIAL, "")),
                    })
                _LOGGER.error("KUBE re-provision FAILED for %s: %s\nStep trace:\n  %s",
                              mac, result.get("error") or "unknown error", trace)
                errors["base"] = "provision_failed"
        return self.async_show_form(
            step_id="reconfigure_provision",
            data_schema=vol.Schema({vol.Required("secret_code"): str}),
            errors=errors,
        )

    async def async_step_reconfigure_passkey(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        entry = self._get_reconfigure_entry()
        if user_input is not None:
            return self.async_update_reload_and_abort(entry, data={
                **entry.data, CONF_PASSKEY: _norm_passkey(user_input[CONF_PASSKEY]),
            })
        return self.async_show_form(
            step_id="reconfigure_passkey",
            data_schema=vol.Schema({
                vol.Required(CONF_PASSKEY, default=entry.data.get(CONF_PASSKEY, "")): _SECRET,
            }),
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
