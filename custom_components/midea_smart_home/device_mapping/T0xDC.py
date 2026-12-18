from custom_components.midea_smart_home.device_mapping._common import *

DEVICE_MAPPING = {
    "default": {
        "rationale": ["off", "on"],
        "entities": {
            Platform.SWITCH: {
                "power": {
                    "device_class": SwitchDeviceClass.SWITCH
                },
                "control_status": {
                    "rationale": ["pause", "start"]
                },
                "sterilize": {
                    "device_class": SwitchDeviceClass.SWITCH,
                    "rationale": [0, 1]
                },
                "prevent_wrinkle_switch": {
                    "device_class": SwitchDeviceClass.SWITCH,
                    "rationale": [0, 1]
                },
            },
            Platform.SELECT: {
                "program": {
                    "options": {
                        "baby_clothes": {"program": "baby_clothes"},
                        "bed_clothes": {"program": "bed_clothes"},
                        "cotton": {"program": "cotton"},
                        "dehumidification": {"program": "dehumidification"},
                        "down_jacket": {"program": "down_jacket"},
                        "fiber": {"program": "fiber"},
                        "fresh_air": {"program": "fresh_air"},
                        "jean": {"program": "jean"},
                        "mixed_wash": {"program": "mixed_wash"},
                        "outdoor": {"program": "outdoor"},
                        "quick_dry_20": {"program": "quick_dry_20"},
                        "shirt": {"program": "shirt"},
                        "sport_clothes": {"program": "sport_clothes"},
                        "towel": {"program": "towel"},
                        "underwear": {"program": "underwear"},
                        "warm_clothes": {"program": "warm_clothes"}
                    }
                },
                "intensity": {
                    "options": {
                        "off": {"intensity": "1"},
                        "10": {"intensity": "2"},
                        "20": {"intensity": "3"},
                        "30": {"intensity": "4"},
                        "40": {"intensity": "5"}
                    }
                }
            },
            Platform.BINARY_SENSOR: {
                "microswitch": {
                    "device_class": BinarySensorDeviceClass.OPENING,
                    "translation_key": "door_opened"
                }
            },
            Platform.SENSOR: {
                "running_status": {
                    "device_class": SensorDeviceClass.ENUM
                },
                "remain_time": {
                    "device_class": SensorDeviceClass.DURATION,
                    "unit_of_measurement": UnitOfTime.MINUTES,
                    "state_class": SensorStateClass.MEASUREMENT
                },
                "progress": {
                    "device_class": SensorDeviceClass.ENUM
                },
                "error_code": {
                    "device_class": SensorDeviceClass.ENUM
                },
                "dry_time": {
                    "device_class": SensorDeviceClass.DURATION,
                    "unit_of_measurement": UnitOfTime.MINUTES,
                    "state_class": SensorStateClass.MEASUREMENT
                }
            }
        }
    },
    "default_clothes_dryer": {
        "rationale": ["off", "on"],
        "entities": {
            Platform.SWITCH: {
                "power": {
                    "device_class": SwitchDeviceClass.SWITCH
                },
                "control_status": {
                    "rationale": ["pause", "start"]
                },
                "sterilize": {
                    "device_class": SwitchDeviceClass.SWITCH,
                    "rationale": [0, 1]
                },
                "prevent_wrinkle_switch": {
                    "device_class": SwitchDeviceClass.SWITCH,
                    "rationale": [0, 1]
                },
            },
            Platform.SELECT: {
                "program": {
                    "options": {
                        "baby_clothes": {"program": "baby_clothes"},
                        "bed_clothes": {"program": "bed_clothes"},
                        "cotton": {"program": "cotton"},
                        "dehumidification": {"program": "dehumidification"},
                        "down_jacket": {"program": "down_jacket"},
                        "fiber": {"program": "fiber"},
                        "fresh_air": {"program": "fresh_air"},
                        "jean": {"program": "jean"},
                        "mixed_wash": {"program": "mixed_wash"},
                        "outdoor": {"program": "outdoor"},
                        "quick_dry_20": {"program": "quick_dry_20"},
                        "shirt": {"program": "shirt"},
                        "sport_clothes": {"program": "sport_clothes"},
                        "towel": {"program": "towel"},
                        "underwear": {"program": "underwear"},
                        "warm_clothes": {"program": "warm_clothes"}
                    }
                },
                "intensity": {
                    "options": {
                        "off": {"intensity": "1"},
                        "10": {"intensity": "2"},
                        "20": {"intensity": "3"},
                        "30": {"intensity": "4"},
                        "40": {"intensity": "5"}
                    }
                }
            },
            Platform.BINARY_SENSOR: {
                "microswitch": {
                    "device_class": BinarySensorDeviceClass.OPENING,
                    "translation_key": "door_opened"
                }
            },
            Platform.SENSOR: {
                "running_status": {
                    "device_class": SensorDeviceClass.ENUM
                },
                "remain_time": {
                    "device_class": SensorDeviceClass.DURATION,
                    "unit_of_measurement": UnitOfTime.MINUTES,
                    "state_class": SensorStateClass.MEASUREMENT
                },
                "progress": {
                    "device_class": SensorDeviceClass.ENUM
                },
                "error_code": {
                    "device_class": SensorDeviceClass.ENUM
                },
                "dry_time": {
                    "device_class": SensorDeviceClass.DURATION,
                    "unit_of_measurement": UnitOfTime.MINUTES,
                    "state_class": SensorStateClass.MEASUREMENT
                }
            }
        }
    },
    "38208347": {
        "rationale": ["off", "on"],
        "entities": {
            Platform.SWITCH: {
                "power": {
                    "device_class": SwitchDeviceClass.SWITCH
                },
                "control_status": {
                    "rationale": ["pause", "start"]
                },
                "sterilize": {
                    "device_class": SwitchDeviceClass.SWITCH,
                    "rationale": [0, 1]
                },
                "prevent_wrinkle_switch": {
                    "device_class": SwitchDeviceClass.SWITCH,
                    "rationale": [0, 1]
                },
                "dry_night": {
                    "device_class": SwitchDeviceClass.SWITCH,
                    "rationale": [0, 1],
                    "translation_key": "nightly"
                }
            },
            Platform.SELECT: {
                "program": {
                    "options": {
                        "mixed_wash": {"program": "mixed_wash"},
                        "small_piece_dry": {"program": "small_piece_dry"},
                        "down_jacket": {"program": "down_jacket"},
                        "fixed_time_dry": {"program": "fixed_time_dry"},
                        "cotton": {"program": "cotton"},
                        "baby_clothes": {"program": "baby_clothes"},
                        "shirt": {"program": "shirt"},
                        "towel": {"program": "towel"},
                        "sterilize": {"program": "sterilize"},
                        "quick_dry": {"program": "quick_dry"},
                        "sport_clothes": {"program": "sport_clothes"},
                        "underwear": {"program": 101},
                        "jean": {"program": "jean"},
                        "wool": {"program": "wool"},
                        "big": {"program": "big"},
                        "windbreaker": {"program": 123},
                        "windcoat": {"program": 60},
                        "silk": {"program": "silk"},
                        "uniforms": {"program": "uniforms"},
                        "fleece_blanket": {"program": 136},
                        "polar_fleece": {"program": 97}
                    }
                },
                "intensity": {
                    "options": {
                        "iron_now": {"intensity": "1"},
                        "wear_now": {"intensity": "2"},
                        "store": {"intensity": "3"}
                    }
                }
            },
            Platform.BINARY_SENSOR: {
                "microswitch": {
                    "device_class": BinarySensorDeviceClass.OPENING,
                    "translation_key": "door_opened"
                }
            },
            Platform.SENSOR: {
                "running_status": {
                    "device_class": SensorDeviceClass.ENUM
                },
                "remain_time": {
                    "device_class": SensorDeviceClass.DURATION,
                    "unit_of_measurement": UnitOfTime.MINUTES,
                    "state_class": SensorStateClass.MEASUREMENT
                },
                "progress": {
                    "device_class": SensorDeviceClass.ENUM
                },
                "error_code": {
                    "device_class": SensorDeviceClass.ENUM
                },
                "dry_time": {
                    "device_class": SensorDeviceClass.DURATION,
                    "unit_of_measurement": UnitOfTime.MINUTES,
                    "state_class": SensorStateClass.MEASUREMENT
                }
            }
        }
    },
    "38207821": {
        "rationale": ["off", "on"],
        "entities": {
            # Appointment start time: the device delay counts to the program
            # START. Picking a time only parks a pending value; the
            # appointment switch arms it. The dryer control frame is TLV
            # based, so only listed keys travel.
            Platform.TIME: {
                "appointment_time": {
                    "translation_key": "appointment_start_time",
                    "time_mode": "start",
                    "target_keys": {"duration": "appointment_time"},
                    # The Lua maps the "start" string to TLV 0x02 = 1, the
                    # same command the app sends after setting the delay.
                    "command": {"appointment": 1, "control_status": "start"},
                    "armed_key": "appointment",
                    "armed_on": 1,
                },
            },
            Platform.LOCK: {
                "baby_lock": {
                    "translation_key": "child_lock",
                    "rationale": [0, 1],
                }
            },
            Platform.SWITCH: {
                "appointment": {
                    # ON arms with the pending start time (or the device's
                    # current delay) plus the start command the app sends
                    # after setting the delay; OFF cancels and clears.
                    "translation_key": "appointment_switch",
                    "rationale": [0, 1],
                    "command_on": {"appointment": 1, "control_status": "start"},
                    # Cancel: clear the flag AND pause — once armed the machine
                    # sits in its delay state, and a flag-only frame leaves the
                    # countdown running (the machine's own delay_pause state).
                    "command_off": {"appointment": 0, "control_status": "pause"},
                    "pending_time_key": "appointment_time",
                    "pending_fields": {"duration": "appointment_time"}
                },
                "power": {
                    "device_class": SwitchDeviceClass.SWITCH
                },
                "control_status": {
                    "rationale": ["pause", "start"]
                },
                "sterilize": {
                    "device_class": SwitchDeviceClass.SWITCH,
                    "rationale": [0, 1],
                    "translation_key": "multi_dimensional_sterilize",
                    "command_on": {
                        "protocol": "02dc",
                        "sterilize": 1
                    },
                    "command_off": {
                        "protocol": "02dc",
                        "sterilize": 0
                    }
                },
                "prevent_wrinkle_switch": {
                    "device_class": SwitchDeviceClass.SWITCH,
                    "rationale": [0, 1]
                },
                "temperature_level": {
                    "device_class": SwitchDeviceClass.SWITCH,
                    "rationale": [0, 1],
                    "translation_key": "low_temp_dry"
                },
                "flash_dry": {
                    "device_class": SwitchDeviceClass.SWITCH,
                    "rationale": [0, 1],
                    "translation_key": "quick_dry_switch"
                },
                "jet": {
                    "device_class": SwitchDeviceClass.SWITCH,
                    "rationale": [0, 1],
                    "translation_key": "six_d_air_flow_dry"
                },
                "dry_night": {
                    "device_class": SwitchDeviceClass.SWITCH,
                    "rationale": [0, 1],
                    "translation_key": "nightly"
                }
            },
            Platform.SELECT: {
                "program": {
                    "options": {
                        "mixed_dry": {"program": "mixed_wash"},
                        "big_dry": {"program": "big_dry"},
                        "down_jacket": {"program": "down_jacket"},
                        "fixed_time_dry": {"program": "fixed_time_dry"},
                        "baby_clothes": {"program": "baby_clothes"},
                        "shirt": {"program": "shirt"},
                        "sterilize": {"program": "sterilize"},
                        "quick_dry_3kg": {"program": 127, "control_only": {"useCycleValue": 1}},
                        "wool": {"program": "wool"},
                        "jacket": {"program": 60, "control_only": {"useCycleValue": 1}},
                        "hot_air_dry": {"program": "hot_air_dry"},
                        "cold_air_fresh_air": {"program": "cold_air_fresh_air"},
                        "sterilize_remove_mite": {"program": 83, "control_only": {"useCycleValue": 1}},
                        "sun_quilt": {"program": "sun_quilt"},
                        "steam_care": {"program": "steam_care"},
                        "jacket_care": {"program": 81, "control_only": {"useCycleValue": 1}},
                        "silk": {"program": "silk"},
                        "shirt_care": {"program": 68, "control_only": {"useCycleValue": 1}},
                        "trench_coat_care": {"program": 67, "control_only": {"useCycleValue": 1}},
                        "small_piece_dry": {"program": "small_piece_dry"},
                        "quick_dry": {"program": "quick_dry"},
                        "cotton": {"program": "cotton"},
                        "towel": {"program": "towel"},
                        "jean": {"program": "jean"},
                        "trench_coat": {"program": 123, "control_only": {"useCycleValue": 1}},
                        "steam_bucket_self_clean": {"program": "bucket_self_clean"},
                        "pet_remove_mite": {"program": 82, "control_only": {"useCycleValue": 1}},
                        "woolen": {"program": 121, "control_only": {"useCycleValue": 1}},
                        "wool_coat": {"program": 78, "control_only": {"useCycleValue": 1}},
                        "seasonal_refresh": {"program": 89, "control_only": {"useCycleValue": 1}}
                    }
                },
                "intensity": {
                    "translation_key": "dryness_level",
                    "options": {
                        "slightly_dry_for_ironing": {"intensity": 1},
                        "fully_dry_for_wearing": {"intensity": 2},
                        "extra_dry_for_storage": {"intensity": 3}
                    }
                },
                "wind_level": {
                    "options": {
                        "silent": {"wind_level": 1},
                        "gentle": {"wind_level": 2},
                        "strong": {"wind_level": 3}
                    }
                },
                "forget_no_worry_time": {
                    "options": {
                        "0h": {"forget_no_worry_time": 0},
                        "2h": {"forget_no_worry_time": 2},
                        "4h": {"forget_no_worry_time": 4},
                        "6h": {"forget_no_worry_time": 6},
                        "8h": {"forget_no_worry_time": 8}
                    }
                }
            },
            Platform.BINARY_SENSOR: {
                "door_warn": {
                    "device_class": BinarySensorDeviceClass.OPENING,
                    "translation_key": "door_opened"
                }
            },
            Platform.SENSOR: {
                "running_status": {
                    "device_class": SensorDeviceClass.ENUM
                },
                "remain_time": {
                    "device_class": SensorDeviceClass.DURATION,
                    "unit_of_measurement": UnitOfTime.MINUTES,
                    "state_class": SensorStateClass.MEASUREMENT
                },
                "progress": {
                    "device_class": SensorDeviceClass.ENUM
                },
                "error_code": {
                    "device_class": SensorDeviceClass.ENUM
                },
                "dry_time": {
                    "device_class": SensorDeviceClass.DURATION,
                    "unit_of_measurement": UnitOfTime.MINUTES,
                    "state_class": SensorStateClass.MEASUREMENT
                },
                "appointment_time": {
                    "device_class": SensorDeviceClass.DURATION,
                    "unit_of_measurement": UnitOfTime.MINUTES,
                    "state_class": SensorStateClass.MEASUREMENT,
                    "translation_key": "appointment_time"
                }
            }
        }
    },
    "38205789": {
        "rationale": ["off", "on"],
        "entities": {
            Platform.SWITCH: {
                "power": {
                    "device_class": SwitchDeviceClass.SWITCH
                },
                "control_status": {
                    "rationale": ["pause", "start"]
                },
                "sterilize": {
                    "device_class": SwitchDeviceClass.SWITCH,
                    "rationale": [0, 1]
                },
                "prevent_wrinkle_switch": {
                    "device_class": SwitchDeviceClass.SWITCH,
                    "rationale": [0, 1]
                },
                "dry_night": {
                    "device_class": SwitchDeviceClass.SWITCH,
                    "rationale": [0, 1],
                    "translation_key": "nightly"
                }
            },
            Platform.SELECT: {
                "program": {
                    "options": {
                        "mixed_wash": {"program": "mixed_wash"},
                        "towel": {"program": "towel"},
                        "underwear": {"program": "underwear"},
                        "down_jacket": {"program": "down_jacket"},
                        "shirt": {"program": "shirt"},
                        "dehumidification": {"program": "dehumidification"},
                        "baby_clothes": {"program": "baby_clothes"},
                        "small_piece_dry": {"program": "small_piece_dry"},
                        "big_dry": {"program": "big_dry"},
                        "sun_quilt": {"program": "sun_quilt"},
                        "wool_nurse": {"program": "wool_nurse"},
                        "quick_dry": {"program": "quick_dry"},
                        "hot_air_dry": {"program": "hot_air_dry"},
                        "cold_air_fresh_air": {"program": "cold_air_fresh_air"},
                        "air_wash": {"program": "air_wash"}
                    }
                },
                "intensity": {
                    "options": {
                        "iron_now": {"intensity": "1"},
                        "wear_now": {"intensity": "2"},
                        "store": {"intensity": "3"}
                    }
                }
            },
            Platform.BINARY_SENSOR: {
                "microswitch": {
                    "device_class": BinarySensorDeviceClass.OPENING,
                    "translation_key": "door_opened"
                }
            },
            Platform.SENSOR: {
                "running_status": {
                    "device_class": SensorDeviceClass.ENUM
                },
                "remain_time": {
                    "device_class": SensorDeviceClass.DURATION,
                    "unit_of_measurement": UnitOfTime.MINUTES,
                    "state_class": SensorStateClass.MEASUREMENT
                },
                "progress": {
                    "device_class": SensorDeviceClass.ENUM
                },
                "error_code": {
                    "device_class": SensorDeviceClass.ENUM
                },
                "dry_time": {
                    "device_class": SensorDeviceClass.DURATION,
                    "unit_of_measurement": UnitOfTime.MINUTES,
                    "state_class": SensorStateClass.MEASUREMENT
                }
            }
        }
    },
    "38207441": {
        "rationale": ["off", "on"],
        "entities": {
            Platform.LOCK: {
                "baby_lock": {
                    "rationale": [0, 1],
                    "translation_key": "child_lock"
                }
            },
            Platform.SWITCH: {
                "power": {
                    "device_class": SwitchDeviceClass.SWITCH
                },
                "control_status": {
                    "device_class": SwitchDeviceClass.SWITCH,
                    "rationale": ["pause", "start"]
                },
                "fresh_anion_switch": {
                    "device_class": SwitchDeviceClass.SWITCH,
                    "rationale": [0, 1]
                },
                "sterilize": {
                    "device_class": SwitchDeviceClass.SWITCH,
                    "rationale": [0, 1]
                },
                "prevent_wrinkle_switch": {
                    "device_class": SwitchDeviceClass.SWITCH,
                    "rationale": [0, 1]
                },
                "eco_dry_switch": {
                    "device_class": SwitchDeviceClass.SWITCH,
                    "rationale": [0, 1]
                },
                "dry_night": {
                    "device_class": SwitchDeviceClass.SWITCH,
                    "rationale": [0, 1],
                    "translation_key": "nightly"
                },
                "remind_sound": {
                    "device_class": SwitchDeviceClass.SWITCH,
                    "rationale": [0, 1]
                },
                "cycle_memory": {
                    "device_class": SwitchDeviceClass.SWITCH,
                    "rationale": [0, 1]
                },
                "light": {
                    "device_class": SwitchDeviceClass.SWITCH,
                    "rationale": [0, 1]
                }
            },
            Platform.SELECT: {
                "program": {
                    "options": {
                        "mixed_wash": {"program": "mixed_wash"},
                        "small_piece_dry": {"program": "small_piece_dry"},
                        "big": {"program": "big_dry"},
                        "quick_dry_20": {"program": "quick_dry_20"},
                        "fixed_time_dry": {"program": "fixed_time_dry"},
                        "down_jacket": {"program": "down_jacket"},
                        "cotton": {"program": "cotton"},
                        "baby_clothes": {"program": "baby_clothes"},
                        "shirt": {"program": "shirt"},
                        "towel": {"program": "towel"},
                        "underwear": {"program": "underwear"},
                        "sport_clothes": {"program": "sport_clothes"},
                        "jean": {"program": "jean"},
                        "wool": {"program": "wool"},
                        "warm_clothes": {"program": "warm_clothes"},
                        "air_wash": {"program": "air_wash"},
                        "sterilize": {"program": "sterilize"},
                        "fresh_air": {"program": "fresh_remove_smell"}
                    }
                },
                "intensity": {
                    "options": {
                        "iron_now": {"intensity": "1"},
                        "wear_now": {"intensity": "2"},
                        "store": {"intensity": "3"}
                    }
                },
                "fresh_air_time": {
                    "options": {
                        "2_hours": {"fresh_air_time": 2},
                        "4_hours": {"fresh_air_time": 4},
                        "6_hours": {"fresh_air_time": 6},
                        "8_hours": {"fresh_air_time": 8}
                    }
                }
            },
            Platform.BINARY_SENSOR: {
                "appointment": {
                    "rationale": [0, 1]
                }
            },
            Platform.SENSOR: {
                "running_status": {
                    "device_class": SensorDeviceClass.ENUM
                },
                "appointment_time": {
                    "device_class": SensorDeviceClass.DURATION,
                    "unit_of_measurement": UnitOfTime.MINUTES,
                    "state_class": SensorStateClass.MEASUREMENT
                },
                "remain_time": {
                    "device_class": SensorDeviceClass.DURATION,
                    "unit_of_measurement": UnitOfTime.MINUTES,
                    "state_class": SensorStateClass.MEASUREMENT
                },
                "progress": {
                    "device_class": SensorDeviceClass.ENUM
                },
                "error_code": {
                    "device_class": SensorDeviceClass.ENUM
                },
                "dry_time": {
                    "device_class": SensorDeviceClass.DURATION,
                    "unit_of_measurement": UnitOfTime.MINUTES,
                    "state_class": SensorStateClass.MEASUREMENT
                }
            }
        }
    }
}
