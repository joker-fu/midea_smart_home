import logging
from datetime import datetime, time
from typing import Any

from homeassistant.components.switch import SwitchDeviceClass, SwitchEntity
from homeassistant.const import Platform
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import MideaCoordinator
from .entity import MideaBaseEntity, iter_midea_device_configs
from .time import build_start_delay

from .midea_lib.logger import prefix_logger

from .midea_lib.logger import prefix_logger

_LOGGER = logging.getLogger(__name__)
_LOGGER = prefix_logger(_LOGGER, "[entity]")

async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    entities = []

    for coordinator, device_id, device_type, sn, sn8, device_name, model, device_mapping in iter_midea_device_configs(hass, entry):
        entities_config = device_mapping.get("entities", {})
        rationale = device_mapping.get("rationale", ["off", "on"])
        switch_config = entities_config.get(Platform.SWITCH, {})

        if switch_config:
            for switch_id, config in switch_config.items():
                switch_rationale = config.get("rationale", rationale)
                condition = config.get("condition")
                command = config.get("command")
                control_key = config.get("control_key")
                status_key = config.get("status_key")
                include_current = config.get("include_current")
                command_on = config.get("command_on")
                command_off = config.get("command_off")
                pending_time_key = config.get("pending_time_key")
                pending_fields = config.get("pending_fields") or {}
                entities.append(
                    MideaSwitchEntity(
                        coordinator, device_id, device_type, sn, sn8, device_name,
                        switch_id, switch_rationale, condition, command, control_key, status_key,
                        include_current, model,
                        config, command_on, command_off,
                        pending_time_key, pending_fields
                    )
                )

    async_add_entities(entities)


class MideaSwitchEntity(MideaBaseEntity, SwitchEntity):
    _attr_device_class = SwitchDeviceClass.SWITCH

    def __init__(
        self,
        coordinator: MideaCoordinator,
        device_id: int,
        device_type: str,
        sn: str,
        sn8: str,
        device_name: str,
        switch_id: str,
        rationale: list = None,
        condition: dict = None,
        command: dict = None,
        control_key: str = None,
        status_key: str = None,
        include_current: list = None,
        model: str = None,
        config: dict = None,
        command_on: dict | None = None,
        command_off: dict | None = None,
        pending_time_key: str | None = None,
        pending_fields: dict | None = None,
    ):
        super().__init__(
            coordinator, device_id, device_type, sn, sn8, device_name, switch_id, model,
            platform_name="switch", config=config, rationale=rationale, condition=condition
        )
        self._switch_id = switch_id
        self._control_key = control_key or switch_id
        # Status attribute to derive on/off from, when it differs from the
        # switch key (e.g. an "appointment" switch driven by work_status).
        self._status_key = status_key or switch_id
        self._command = command
        self._include_current = include_current or []
        self._command_on = command_on
        self._command_off = command_off
        # Appointment switches: when set, arming pulls the picked start time
        # (TIME entity pending value, keyed by the time entity key) into the
        # same frame; pending_fields maps it onto the payload fields.
        self._pending_time_key = pending_time_key
        self._pending_fields = pending_fields or {}

    def _get_status_on_off(self, attribute_key: str) -> bool:
        data = self.coordinator.data or {}
        status = data.get(attribute_key)
        if status is None:
            return False
        try:
            return bool(self._rationale.index(status))
        except ValueError:
            if isinstance(status, int) or status in ['0', '1']:
                return int(status) != 0
            # Handle special states like 'delay_off' which should be treated as 'off'
            if status == 'delay_off':
                return False
            # A switch deriving its state from another attribute
            # (status_key) legitimately sees values outside its rationale.
            if self._status_key == self._switch_id:
                _LOGGER.warning(
                    "status value not in rationale: attribute=%s value=%s rationale=%s",
                    attribute_key, status, self._rationale
                )
        return False

    @property
    def is_on(self) -> bool:
        return self._get_status_on_off(self._status_key)

    def _build_pending_payload(self) -> dict | None:
        """Resolve the delay payload for an arm command (start mode).

        Prefers the start time picked in the TIME entity (pending); falls
        back to the device's current delay so re-arming keeps the existing
        appointment. Returns None (with a warning) when neither yields a
        usable delay — the caller must not arm without a valid time, because
        the Lua encoders write the delay bytes whenever the flag is present.
        """
        target = self.coordinator.take_pending_start(self._pending_time_key)
        if target is not None:
            target_time = time(hour=target.hour, minute=target.minute)
            return build_start_delay(self._pending_fields, target_time, datetime.now())

        if "duration" in self._pending_fields:
            key = self._pending_fields["duration"]
            value = self._get_nested_value(key)
            try:
                minutes = int(value)
            except (TypeError, ValueError):
                minutes = 0
            if minutes in (0, 0xFFFF):
                _LOGGER.warning(
                    "arm without appointment time refused: switch=%s delay=%s",
                    self._switch_id, value,
                )
                return None
            return {key: minutes}

        hour_key = self._pending_fields.get("hour")
        minute_key = self._pending_fields.get("minute")
        try:
            hours = int(self._get_nested_value(hour_key))
            minutes = int(self._get_nested_value(minute_key))
        except (TypeError, ValueError):
            hours = minutes = 0
        if hours <= 0 and minutes <= 0:
            _LOGGER.warning(
                "arm without appointment time refused: switch=%s delay=%s:%s",
                self._switch_id, hours, minutes,
            )
            return None
        return {hour_key: hours, minute_key: minutes}

    async def _async_set_status_on_off(self, attribute_key: str, turn_on: bool) -> None:
        command = self._command_on if turn_on else self._command_off

        pending_payload = None
        if self._pending_time_key:
            if turn_on:
                # Arming must carry the start time in the same frame as the
                # flag; abort (and let HA revert the switch) when unusable.
                pending_payload = self._build_pending_payload()
                if pending_payload is None:
                    return
            else:
                # Cancel also discards an unapplied pick.
                self.coordinator.clear_pending_start(self._pending_time_key)

        if isinstance(command, dict):
            if pending_payload:
                command = {**command, **pending_payload}
            await self.coordinator.async_set_control(command)
            return
        value = self._rationale[int(turn_on)]
        merged_command = {}
        if isinstance(self._command, dict):
            merged_command.update(self._command)
        merged_command[self._control_key] = value
        if pending_payload:
            merged_command.update(pending_payload)

        for attr in self._include_current:
            current_value = self._get_nested_value(attr)
            if current_value is not None:
                merged_command[attr] = current_value

        await self.coordinator.async_set_control(merged_command)

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._async_set_status_on_off(self._switch_id, True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._async_set_status_on_off(self._switch_id, False)
