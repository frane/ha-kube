"""Constants for the KUBE Gate integration."""
from __future__ import annotations

from homeassistant.const import Platform

DOMAIN = "kube"

PLATFORMS = [Platform.COVER, Platform.BUTTON, Platform.LIGHT, Platform.NUMBER, Platform.SENSOR]

# config entry keys
CONF_VENDOR = "vendor"
CONF_MAC = "mac"
CONF_PASSKEY = "passkey"
CONF_NAME = "name"
CONF_SERIAL = "serial"
# cloud (optional)
CONF_EMAIL = "email"
CONF_REFRESH_TOKEN = "refresh_token"
CONF_KEY_P = "key_p"
CONF_KEY_Q = "key_q"
CONF_INSTALLATION_ID = "installation_id"
CONF_GATE_PEM = "gate_pem"
CONF_ESP_AUTH_ID = "esp_auth_id"

# options
CONF_SCAN_INTERVAL = "scan_interval"
DEFAULT_SCAN_INTERVAL = 30   # seconds between BLE status polls
MIN_SCAN_INTERVAL = 0        # 0 = disable periodic polling (status only after commands)
MAX_SCAN_INTERVAL = 3600
