import logging
import math
from datetime import time, datetime, timedelta
from typing import Any

from homeassistant.components.time import TimeEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .coordinator import MideaCoordinator
from .entity import MideaBaseEntity, iter_midea_device_configs

from .midea_lib.logger import prefix_logger

_LOGGER = logging.getLogger(__name__)
_LOGGER = prefix_logger(_LOGGER, "[entity]")

# Appointment delay bounds: laundry/dishwasher appointments start at most
# one day ahead.
APPOINTMENT_DELAY_MIN_MINUTES = 1
APPOINTMENT_DELAY_MAX_MINUTES = 1440

def resolve_start_delay(target: time, now: datetime) -> int | None:
    """Convert a picked start clock time into a delay in minutes.

    The device appointment field is "minutes until the program starts", so
    the user picks the start clock directly and the delay is simply
    target-minus-now. A target earlier than now wraps to tomorrow (+24h).
    Returns None (with a warning) when the delay falls outside the protocol
    bounds so callers can refuse to send a bad frame.
    """
    target_datetime = datetime.combine(now.date(), target)
    delay = target_datetime - now
    if delay.total_seconds() <= 0:
        delay += timedelta(hours=24)
    minutes = math.ceil(delay.total_seconds() / 60)
    if minutes < APPOINTMENT_DELAY_MIN_MINUTES or minutes > APPOINTMENT_DELAY_MAX_MINUTES:
        _LOGGER.warning(
            "appointment delay out of range: target=%s minutes=%s",
            target, minutes
        )
        return None
    return minutes

def build_start_delay(target_keys: dict, target: time, now: datetime) -> dict | None:
    """Build the control payload fields for a picked start time.

    Maps the resolved delay onto either a single duration field or separate
    hour/minute fields, mirroring target_keys of the classic modes.
    """
    minutes = resolve_start_delay(target, now)
    if minutes is None:
        return None
    if "duration" in target_keys:
        return {target_keys["duration"]: minutes}
    if "hour" in target_keys and "minute" in target_keys:
        return {
            target_keys["hour"]: minutes // 60,
            target_keys["minute"]: minutes % 60,
        }
    _LOGGER.error("appointment target_keys missing: keys=%s", sorted(target_keys))
    return None

async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    entities = []

    for coordinator, device_id, device_type, sn, sn8, device_name, model, device_mapping in iter_midea_device_configs(
        hass, entry
    ):
        entities_config = device_mapping.get("entities", {})
        time_config = entities_config.get(Platform.TIME, {})

        if time_config:
            for time_id, config in time_config.items():
                entities.append(
                    MideaTimeEntity(
                        coordinator, device_id, device_type, sn, sn8, device_name,
                        time_id, config, model
                    )
                )

    async_add_entities(entities)


class MideaTimeEntity(MideaBaseEntity, TimeEntity):
    """Time entity that can work with either absolute or relative time."""

    def __init__(
        self,
        coordinator: MideaCoordinator,
        device_id: int,
        device_type: str,
        sn: str,
        sn8: str,
        device_name: str,
        entity_key: str,
        config: dict,
        model: str = None,
    ):
        super().__init__(
            coordinator, device_id, device_type, sn, sn8, device_name, entity_key, model,
            platform_name="time", config=config, condition=config.get("condition")
        )
        self._target_keys = config.get("target_keys", {})
        self._translation_key = config.get("translation_key")
        # Thing mode: cloud_v2 time properties read/written via a single
        # thing_key + field + value_format (e.g. minutes since midnight).
        self._thing_mode = "thing_key" in config
        self._value_format = config.get("value_format", "HHmm")
        # Determine time mode:
        # - "direct": device receives absolute time directly (user input -> device)
        # - "convert": device receives relative time/duration (user input -> convert to duration -> device)
        # - "start": appointment start time. Picking only parks a pending
        #   value; the appointment switch arms it. See
        #   resolve_start_delay/build_start_delay above.
        self._time_mode = config.get("time_mode", "convert")
        # Start-mode config: how to detect "armed".
        self._armed_key = config.get("armed_key")
        self._armed_on = config.get("armed_on")
        # Optional calculated status key holding the armed delay as one
        # number (e.g. the dishwasher's order_set_time), preferred over the
        # raw target_keys when deriving the displayed start clock.
        self._duration_key = config.get("duration_key")
        # Key under which the pending pick is parked on the coordinator.
        self._pending_key = config.get("pending_key", entity_key)
        # Check if using single duration field or separate hour/minute fields
        self._use_duration = "duration" in self._target_keys

    def _parse_thing_time(self, raw: Any) -> time | None:
        """Parse a cloud_v2 thing property value into a time object."""
        if raw is None:
            return None
        try:
            if self._value_format == "minutes":
                total = int(raw)
                if total == 0:
                    return None
                return time(hour=total // 60, minute=total % 60)
            if self._value_format == "hh:mm":
                parts = str(raw).split(":")
                return time(hour=int(parts[0]), minute=int(parts[1]))
            total = int(raw)
            return time(hour=total // 100, minute=total % 100)
        except (ValueError, TypeError, IndexError):
            _LOGGER.warning("thing time parse failed: entity=%s value=%s", self._entity_key, raw)
            return None

    def _is_armed(self) -> bool:
        """Whether the device reports the appointment as armed (start mode)."""
        if not self._armed_key:
            return False
        value = (self.coordinator.data or {}).get(self._armed_key)
        if value is None:
            return False
        if isinstance(self._armed_on, str):
            return value == self._armed_on
        try:
            # Numeric armed value: the device may report wider bit fields
            # (e.g. the dryer's 2-bit appointment slot), so any nonzero
            # means armed, matching the switch rationale fallback.
            return int(value) != 0
        except (TypeError, ValueError):
            return False

    def _start_native_value(self) -> time | None:
        """Start clock for time_mode="start"."""
        if not self.coordinator.data:
            return None

        pending = self.coordinator.pending_start.get(self._pending_key)
        if not self._is_armed():
            # Not armed yet: show the parked pick so the entity reflects the
            # selection until the appointment switch applies it.
            if pending is not None:
                return time(hour=pending.hour, minute=pending.minute)
            return None

        # Armed: the device delay counts to the program start, so the start
        # clock is now + delay.
        duration_key = self._duration_key or self._target_keys.get("duration")
        if duration_key is not None:
            minutes = self.coordinator.data.get(duration_key)
            if minutes is None:
                return None
            try:
                minutes = int(minutes)
            except (TypeError, ValueError):
                return None
            # Unset appointment: 0, or the 0xFFFF protocol sentinel.
            if minutes in (0, 0xFFFF):
                return None
            start = datetime.now() + timedelta(minutes=minutes)
            return time(hour=start.hour, minute=start.minute)
        return None

    @property
    def native_value(self) -> time | None:
        """Return the current time value."""
        if not self.coordinator.data:
            return None

        if self._time_mode == "start":
            return self._start_native_value()

        if self._thing_mode:
            # cloud_v2: flattened dotted keys hold the nested field value
            return self._parse_thing_time(self.coordinator.data.get(self._entity_key))

        if self._use_duration:
            # Single duration field mode
            duration_minutes = self.coordinator.data.get(self._target_keys.get("duration"))

            if duration_minutes is None:
                return None

            try:
                duration_minutes = int(duration_minutes)

                # Unset timer: 0 on most devices; 0xFFFF (65535) is the
                # protocol "no value" sentinel some devices report instead.
                if duration_minutes in (0, 0xFFFF):
                    return None

                if self._time_mode == "convert":
                    # Device uses relative time: convert duration to target time
                    now = datetime.now()
                    target_time = now + timedelta(minutes=duration_minutes)
                    # Return time without seconds and microseconds
                    return time(hour=target_time.hour, minute=target_time.minute)
                else:
                    # Device uses absolute time: convert duration to time format
                    hours = duration_minutes // 60
                    minutes = duration_minutes % 60
                    return time(hour=min(hours, 23), minute=min(minutes, 59))
            except (ValueError, TypeError):
                _LOGGER.warning("duration conversion failed: entity=%s", self._entity_key)
                return None
        else:
            # Separate hour/minute fields mode
            hours = self.coordinator.data.get(self._target_keys.get("hour"))
            minutes = self.coordinator.data.get(self._target_keys.get("minute"))

            if hours is None or minutes is None:
                return None

            try:
                hours = int(hours)
                minutes = int(minutes)

                # Check if timer is not set (both hours and minutes are 0)
                if hours == 0 and minutes == 0:
                    return None

                if self._time_mode == "convert":
                    # Device uses relative time: convert absolute time to duration
                    # User input 15:30 -> convert to "how long from now" -> send to device
                    now = datetime.now()
                    target_time = now + timedelta(hours=hours, minutes=minutes)
                    # Return time without seconds and microseconds
                    return time(hour=target_time.hour, minute=target_time.minute)
                else:
                    # Device uses absolute time: directly show the time value
                    # User input 15:30 -> show 15:30 -> send 15:30 to device
                    return time(hour=min(hours, 23), minute=min(minutes, 59))
            except (ValueError, TypeError):
                _LOGGER.warning("time conversion failed: entity=%s", self._entity_key)
                return None

    def _handle_coordinator_update(self) -> None:
        # Start mode: once the device reports the appointment as armed the
        # pending pick has been consumed by the arm frame, so drop it —
        # otherwise a later device-side cancel would resurrect a stale
        # selection. Pending lives outside coordinator.data and cannot be
        # clobbered by status polling.
        if self._time_mode == "start" and self._is_armed():
            self.coordinator.clear_pending_start(self._pending_key)
        super()._handle_coordinator_update()

    async def _async_set_start_value(self, value: time) -> None:
        """Store or apply a picked start time (time_mode="start")."""
        now = datetime.now()
        if resolve_start_delay(value, now) is None:
            return

        if self._is_armed():
            # Device already armed: apply immediately, flag and time in the
            # same frame (the Lua encoders only write the delay when the
            # appointment flag travels along).
            payload = build_start_delay(self._target_keys, value, now)
            if payload is None:
                return
            command = dict(self._config.get("command", {}))
            command.update(payload)
            await self.coordinator.async_set_control(command)
            self.coordinator.clear_pending_start(self._pending_key)
            return

        # Not armed: park the pick as pending — the appointment switch sends
        # flag + delay in one frame when armed. No command goes out here so
        # partially picked times never arm the appointment.
        target = datetime.combine(now.date(), value)
        if target <= now:
            target += timedelta(days=1)
        self.coordinator.set_pending_start(self._pending_key, target)
        self.async_write_ha_state()

    async def async_set_value(self, value: time) -> None:
        """Set the time value."""
        try:
            now = datetime.now()

            # Get command configuration if exists
            command_config = self._config.get("command", {})

            if self._time_mode == "start":
                await self._async_set_start_value(value)
                return

            if self._thing_mode:
                # cloud_v2: write the formatted value into the nested field
                if self._value_format == "minutes":
                    formatted: Any = value.hour * 60 + value.minute
                elif self._value_format == "hh:mm":
                    formatted = value.strftime("%H:%M")
                else:
                    formatted = int(value.strftime("%H%M"))
                command = {self._entity_key: formatted, **command_config}
            elif self._use_duration:
                # Single duration field mode
                if "duration" not in self._target_keys:
                    _LOGGER.error("target_keys missing: key=duration entity=%s", self._entity_key)
                    return

                if self._time_mode == "convert":
                    # Convert target time to duration
                    target_datetime = datetime.combine(now.date(), value)
                    time_diff = target_datetime - now

                    # Handle case where target time is earlier than current time (next day)
                    if time_diff.total_seconds() < 0:
                        time_diff += timedelta(hours=24)

                    # Use ceiling to ensure we reach the target time
                    total_minutes = math.ceil(time_diff.total_seconds() / 60)

                    command = {
                        self._target_keys["duration"]: total_minutes,
                        **command_config  # Merge with additional command config
                    }
                else:
                    # Direct mode: convert time to duration
                    total_minutes = value.hour * 60 + value.minute

                    command = {
                        self._target_keys["duration"]: total_minutes,
                        **command_config
                    }
            else:
                # Separate hour/minute fields mode
                if "hour" not in self._target_keys or "minute" not in self._target_keys:
                    _LOGGER.error("target_keys missing: key=hour/minute entity=%s", self._entity_key)
                    return

                if self._time_mode == "convert":
                    # Device uses relative time: convert user's target time to duration
                    # User inputs 15:30, calculate how long from now, send duration to device
                    target_datetime = datetime.combine(now.date(), value)
                    time_diff = target_datetime - now

                    # Handle case where target time is earlier than current time (next day)
                    if time_diff.total_seconds() < 0:
                        time_diff += timedelta(hours=24)

                    # Use ceiling to ensure we reach the target time
                    total_seconds = math.ceil(time_diff.total_seconds())
                    hours = total_seconds // 3600
                    minutes = (total_seconds % 3600) // 60

                else:
                    # Device uses absolute time: directly send the time value
                    # User inputs 15:30, send 15:30 (hour=15, minute=30) to device
                    hours = value.hour
                    minutes = value.minute

                # Send to device
                command = {
                    self._target_keys["hour"]: hours,
                    self._target_keys["minute"]: minutes,
                    **command_config
                }

            await self.coordinator.async_set_control(command)

        except Exception as e:
            _LOGGER.error("set time value failed: entity=%s error=%s", self._entity_key, str(e))
            raise
