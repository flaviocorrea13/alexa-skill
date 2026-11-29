"""Diagnostics support for the Alexa MA Skill integration."""

from __future__ import annotations

import ipaddress
import re
from collections.abc import Mapping
from typing import Any
from urllib.parse import urlsplit

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.redact import async_redact_data

from .api import DetailedStatus
from .const import (
    CONF_ADDON_SLUG,
    CONF_BASE_URL,
    CONF_ENABLE_APL,
    CONF_IGNORE_HTTPS,
    CONF_LOCALE,
    CONF_MA_API_TOKEN,
    CONF_MA_API_URL,
    CONF_MA_HOSTNAME,
    CONF_MANAGED,
    CONF_PASSWORD,
    CONF_SCAN_INTERVAL,
    CONF_SKILL_HOSTNAME,
    CONF_SKILL_ID,
    CONF_SKIP_URL_VALIDATION,
    DOMAIN,
)
from .coordinator import AlexaMaSkillData
from .supervisor import SupervisorOperationError, SupervisorUnavailableError
from .util import (
    html_to_text,
    mask_skill_identifier,
    mask_skill_ids_in_text,
    redact_stream_urls,
)

TO_REDACT = {
    CONF_PASSWORD,
    CONF_MA_API_TOKEN,
    "password",
    "APP_PASSWORD",
    "MA_API_TOKEN",
    "token",
    "access_token",
    "refresh_token",
    "streamUrl",
    "stream_url",
    "audioSources",
}

# Diagnostics export only reviewed fields. New entry, add-on, or MA API fields
# are dropped until they are explicitly added to an allowlist, so a future
# secret cannot be published accidentally.
ENTRY_DATA_ALLOWLIST: tuple[str, ...] = (
    CONF_MANAGED,
    CONF_ADDON_SLUG,
    CONF_BASE_URL,
    CONF_SKILL_HOSTNAME,
    CONF_MA_HOSTNAME,
    CONF_LOCALE,
    CONF_ENABLE_APL,
    CONF_SKIP_URL_VALIDATION,
    CONF_SKILL_ID,
    CONF_MA_API_URL,
    CONF_SCAN_INTERVAL,
    CONF_IGNORE_HTTPS,
)

ENTRY_OPTIONS_ALLOWLIST: tuple[str, ...] = ENTRY_DATA_ALLOWLIST

ADDON_OPTIONS_ALLOWLIST: tuple[str, ...] = (
    "SKILL_HOSTNAME",
    "MA_HOSTNAME",
    "PORT",
    "LOCALE",
    "TZ",
    "AWS_DEFAULT_REGION",
    "ENABLE_APL",
    "SKIP_URL_VALIDATION",
    "SKILL_ID",
    "MA_API_URL",
)

MA_API_STATES: frozenset[str] = frozenset(
    {"idle", "off", "paused", "playing", "stopped", "unknown"}
)
ENDPOINT_SCHEMES: frozenset[str] = frozenset({"http", "https", "ws", "wss"})
HTTP_SCHEMES: frozenset[str] = frozenset({"http", "https"})
_DNS_LABEL = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?")


def _allowlisted(
    source: Mapping[str, Any] | None, allowed: tuple[str, ...]
) -> dict[str, Any]:
    """Return only the allowlisted keys that are present in a mapping."""
    if not source:
        return {}
    return {key: source[key] for key in allowed if key in source}


def _valid_hostname(host: str) -> bool:
    """Return True for a literal IPv4/IPv6 address or a syntactically valid DNS name."""
    if ":" in host:
        try:
            ipaddress.IPv6Address(host)
        except ValueError:
            return False
        return True

    if all(character in "0123456789." for character in host):
        try:
            ipaddress.IPv4Address(host)
        except ValueError:
            return False
        return True

    if len(host) > 253:
        return False
    candidate = host[:-1] if host.endswith(".") else host
    if not candidate:
        return False
    return all(_DNS_LABEL.fullmatch(label) for label in candidate.split("."))


def _safe_endpoint_url(
    value: Any, allowed_schemes: frozenset[str] = ENDPOINT_SCHEMES
) -> str | None:
    """Return only the scheme and origin of a configured endpoint URL."""
    if not isinstance(value, str):
        return None
    text = value.strip()
    if not text:
        return None
    if any(ord(character) < 0x21 or ord(character) == 0x7F for character in text):
        return None
    try:
        parsed = urlsplit(text)
        port = parsed.port
    except ValueError:
        return None
    if parsed.scheme.lower() not in allowed_schemes:
        return None
    if "@" in parsed.netloc:
        return None
    if not parsed.hostname or parsed.username or parsed.password:
        return None
    if any(character in parsed.hostname for character in "\\@%"):
        return None
    if not _valid_hostname(parsed.hostname):
        return None
    if port is not None and not 1 <= port <= 65535:
        return None
    host = parsed.hostname
    if ":" in host:
        host = f"[{host}]"
    if port is not None:
        host = f"{host}:{port}"
    return f"{parsed.scheme.lower()}://{host}"


def _sanitize_url_field(
    payload: dict[str, Any],
    key: str,
    allowed_schemes: frozenset[str] = ENDPOINT_SCHEMES,
) -> None:
    """Replace an endpoint URL with its origin or drop the field when unsafe."""
    if key not in payload:
        return
    safe = _safe_endpoint_url(payload[key], allowed_schemes)
    if safe is None:
        payload.pop(key)
    else:
        payload[key] = safe


def _clean_text(value: str) -> str:
    """Strip HTML, redact stream URLs, and mask skill IDs from diagnostics."""
    return mask_skill_ids_in_text(redact_stream_urls(html_to_text(value)))


def _mask_skill_id_fields(value: Any) -> Any:
    """Recursively mask skill ID fields in diagnostics payloads."""
    if isinstance(value, dict):
        masked: dict[Any, Any] = {}
        for key, item in value.items():
            if (
                isinstance(key, str)
                and key.lower() == "skill_id"
                and isinstance(item, str)
            ):
                masked[key] = mask_skill_identifier(item)
            else:
                masked[key] = _mask_skill_id_fields(item)
        return masked
    if isinstance(value, list):
        return [_mask_skill_id_fields(item) for item in value]
    return value


def _ma_api_details(details: Mapping[str, Any] | None) -> dict[str, Any] | None:
    """Return only typed, controlled fields from the Music Assistant status."""
    if not isinstance(details, Mapping):
        return None
    sanitized: dict[str, Any] = {}

    connected = details.get("connected")
    if isinstance(connected, bool):
        sanitized["connected"] = connected

    volume = details.get("volume")
    if (
        isinstance(volume, (int, float))
        and not isinstance(volume, bool)
        and 0 <= volume <= 100
    ):
        sanitized["volume"] = volume

    muted = details.get("muted")
    if isinstance(muted, bool):
        sanitized["muted"] = muted

    state = details.get("state")
    if isinstance(state, str) and state in MA_API_STATES:
        sanitized["state"] = state

    return sanitized or None


def _detailed_data(detailed: DetailedStatus | None) -> dict[str, Any] | None:
    """Return sanitized detailed status data."""
    if detailed is None:
        return None
    return {
        "skill_html": _clean_text(detailed.skill_html),
        "skill_ask_html": _clean_text(detailed.skill_ask_html),
        "ma_api_html": _clean_text(detailed.ma_api_html),
        "alexa_api_html": _clean_text(detailed.alexa_api_html),
        "metadata_html": _clean_text(detailed.metadata_html),
        "invocations_html": _clean_text(detailed.invocations_html),
        "skill_ask_level": detailed.skill_ask_level.value,
        "ma_api_level": detailed.ma_api_level.value,
        "alexa_api_level": detailed.alexa_api_level.value,
        "ma_api_details": _ma_api_details(detailed.ma_api_details),
        "detected_skill_id": mask_skill_identifier(detailed.detected_skill_id),
    }


def _coordinator_data(data: AlexaMaSkillData | None) -> dict[str, Any] | None:
    """Return sanitized coordinator data."""
    if data is None:
        return None
    return {
        "reachable": data.reachable,
        "http_status": data.http_status,
        "last_check": data.last_check.isoformat() if data.last_check else None,
        "detailed_error_present": data.detailed_error is not None,
        "container_online": data.container_online,
        "addon_installed": data.addon_installed,
        "addon_hostname": data.addon_hostname,
        "addon_version": data.addon_version,
        "https_skill_ok": data.https_skill_ok,
        "https_stream_ok": data.https_stream_ok,
        "stream_url_present": data.stream_url_present,
        "configured_skill_id": mask_skill_identifier(data.configured_skill_id),
        "detected_skill_id": mask_skill_identifier(data.detected_skill_id),
        "suggested_skill_id": mask_skill_identifier(data.suggested_skill_id),
        "skill_id_matches": data.skill_id_matches,
        "detailed": _detailed_data(data.detailed),
    }


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    runtime = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    coordinator = runtime.coordinator if runtime is not None else None
    entry_data = _allowlisted(entry.data, ENTRY_DATA_ALLOWLIST)
    entry_options = _allowlisted(entry.options, ENTRY_OPTIONS_ALLOWLIST)
    _sanitize_url_field(entry_data, CONF_BASE_URL, HTTP_SCHEMES)
    _sanitize_url_field(entry_options, CONF_BASE_URL, HTTP_SCHEMES)
    _sanitize_url_field(entry_data, CONF_MA_API_URL)
    _sanitize_url_field(entry_options, CONF_MA_API_URL)
    diagnostics: dict[str, Any] = {
        "entry": {
            "data": entry_data,
            "options": entry_options,
        },
        "coordinator": _coordinator_data(
            coordinator.data if coordinator is not None else None
        ),
        "addon": None,
    }

    if runtime is not None:
        supervisor = runtime.supervisor
        if supervisor.manager_ready:
            try:
                info = await supervisor.async_get_info()
            except (
                SupervisorOperationError,
                SupervisorUnavailableError,
            ) as err:
                diagnostics["addon"] = {
                    "available": True,
                    "error": type(err).__name__,
                }
            else:
                addon_options = _allowlisted(info.options, ADDON_OPTIONS_ALLOWLIST)
                _sanitize_url_field(addon_options, "MA_API_URL")
                diagnostics["addon"] = {
                    "available": True,
                    "hostname": info.hostname,
                    "version": info.version,
                    "state": getattr(info.state, "value", str(info.state)),
                    "options": addon_options,
                }
        else:
            diagnostics["addon"] = {"available": False}

    return _mask_skill_id_fields(async_redact_data(diagnostics, TO_REDACT))
