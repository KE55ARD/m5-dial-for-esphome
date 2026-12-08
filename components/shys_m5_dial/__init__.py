import json
from pathlib import Path

import esphome.codegen as cg
import esphome.config_validation as cv

from esphome.const import CONF_ID, CONF_NAME
from esphome.components import time


# LIMITS
MAX_DEVICES = 50

# PARAMETER
CONF_DEVICES                          = "devices"
CONF_DEVICE_ENTRY_ID                  = "entity"
CONF_DEVICE_ENTRY_NAME                = "name"
CONF_DEVICE_MODES                     = "modes"

CONF_SCREEN_OFF_TIME                  = "screen_off_time"
CONF_SCREENSAVER                      = "screensaver"
CONF_LONG_PRESS_DURATION              = "long_press_duration"
CONF_SEND_VALUE_DELAY                 = "send_value_delay"
CONF_SEND_VALUE_LOCK                  = "send_value_lock"
CONF_ROTARY_STEP_WIDTH                = "rotary_step_width"
CONF_FONT                             = "font"
CONF_FONT_FACTOR                      = "font_factor"

CONF_DISPLAY_ROTATE                   = "display_rotate"

CONF_TIME_COMPONENT                   = "time_component"
CONF_BACKGROUND_COLOR                 = "background_color"


# ALLGEMEINE MODE PARAMETER
CONF_DEVICE_MODE_ENABLE               = "enable"

# LIGHTS
CONF_DEVICE_LIGHTS                    = "lights"
CONF_DEVICE_LIGHT_RGB_MODE            = "rgb_mode"
CONF_DEVICE_LIGHT_DIMM_MODE           = "dimm_mode"
CONF_DEVICE_LIGHT_WHITE_MODE          = "white_mode"

# DIMM-MODE PARAMETER
CONF_DEVICE_MODE_DIMM_MIN_BRIGHTNESS = "min_brightness"
CONF_DEVICE_MODE_DIMM_MAX_BRIGHTNESS = "max_brightness"

# WHITE-MODE PARAMETER
CONF_DEVICE_MODE_WHITE_MIN_KELVIN     = "min_kelvin"
CONF_DEVICE_MODE_WHITE_MAX_KELVIN     = "max_kelvin"


# CLIMATES
CONF_DEVICE_CLIMATES                  = "climates"
CONF_DEVICE_CLIMATE_TEMP_MODE         = "temp_mode"
CONF_DEVICE_CLIMATE_FAN_MODE          = "fan_mode"
CONF_DEVICE_CLIMATE_FAN_MODES         = "modes"

# TEMP-MODE PARAMETER
CONF_DEVICE_MODE_TEMP_MIN_TEMP        = "min_temperature"
CONF_DEVICE_MODE_TEMP_MAX_TEMP        = "max_temperature"


# COVER
CONF_DEVICE_COVER                     = "covers"
CONF_DEVICE_COVER_POSITION_MODE       = "position_mode"


# SWITCH
CONF_DEVICE_SWITCH                    = "switches"


# FAN
CONF_DEVICE_FAN                       = "fans"
CONF_DEVICE_FAN_SPEED_MODE            = "speed_mode"
CONF_CHANGEABLE_DIRECTION             = "changeable_direction"


# MEDIA PLAYER
CONF_DEVICE_MEDIA_PLAYER              = "media_player"
CONF_DEVICE_MEDIA_PLAYER_PLAY_MODE    = "play_mode"
CONF_DEVICE_MEDIA_PLAYER_SOURCE_MODE  = "source_mode"
CONF_MEDIA_PLAYER_SOURCES             = "sources"
CONF_CONTENT_ID                       = "content_id"
CONF_CONTENT_TYPE                     = "content_type"


# LOCK
CONF_DEVICE_LOCK                      = "lock"
CONF_DEVICE_LOCK_MODE                 = "lock_mode"
CONF_DEVICE_LOCK_OPEN_ON_BUTTON       = "open_on_button"


# NUMBER
CONF_DEVICE_NUMBER                    = "number"
CONF_DEVICE_NUMBER_MODE               = "value_mode"
CONF_DEVICE_NUMBER_UNIT               = "unit"


# TIMER
CONF_DEVICE_TIMER                     = "timer"
CONF_DEVICE_TIMER_MODE                = "timer_mode"





# DEFAULTS
DEFAULT_NAME                           = "M5 Stack Dial"
DEFAULT_SCREEN_OFF_TIME                = 30000
DEFAULT_LONG_PRESS_DURATION            = 1200
DEFAULT_SEND_VALUE_DELAY               = 1200
DEFAULT_SEND_VALUE_LOCK                = 3000
DEFAULT_ROTARY_STEP_WIDTH              = 10
DEFAULT_FONT                           = "default"    #"FreeSans12pt7b"
DEFAULT_FONT_FACTOR                    = 1
DEFAULT_WHITE_MIN_KELVIN               = 2000
DEFAULT_WHITE_MAX_KELVIN               = 6500
DEFAULT_WHITE_MIN_TEMP                 = 4
DEFAULT_WHITE_MAX_TEMP                 = 30
DEFAULT_CLIMATE_ROTARY_STEP_WIDTH      = 1
DEFAULT_MEDIA_PLAYER_ROTARY_STEP_WIDTH = 1
DEFAULT_LOCK_ROTARY_STEP_WIDTH         = 1
DEFAULT_SCREENSAVER                    = "clock"
DEFAULT_CONF_DISPLAY_ROTATE            = 2



SCREENSAVER = ["off", "clock", "digital_clock"]


def _rgb888_to_rgb565(red, green, blue):
    return ((red & 0xF8) << 8) | ((green & 0xFC) << 3) | (blue >> 3)


def background_color(value):
    """Optional screen colour: "#RGB", "#RRGGBB", 0xRRGGBB, or [r, g, b]."""
    if isinstance(value, int) and not isinstance(value, bool):
        if value < 0 or value > 0xFFFFFF:
            raise cv.Invalid(
                "background_color integer must be a 24-bit RGB value such as 0x0000FF"
            )
        red = (value >> 16) & 0xFF
        green = (value >> 8) & 0xFF
        blue = value & 0xFF
    elif isinstance(value, str):
        text = value.strip()
        if text.lower().startswith("0x"):
            text = text[2:]
        if text.startswith("#"):
            text = text[1:]
        if len(text) == 3:
            text = "".join(ch * 2 for ch in text)
        if len(text) != 6 or any(ch not in "0123456789abcdefABCDEF" for ch in text):
            raise cv.Invalid(
                'background_color must be "#RRGGBB", "#RGB", or [r, g, b] (0-255)'
            )
        red = int(text[0:2], 16)
        green = int(text[2:4], 16)
        blue = int(text[4:6], 16)
    elif isinstance(value, (list, tuple)) and len(value) == 3:
        red, green, blue = (cv.int_range(0, 255)(channel) for channel in value)
    else:
        raise cv.Invalid(
            'background_color must be "#RRGGBB", "#RGB", or [r, g, b] (0-255)'
        )
    return _rgb888_to_rgb565(red, green, blue)


# ------------------------------------------------------

shys_m5_dial_ns = cg.esphome_ns.namespace('shys_m5_dial')
ShysM5Dial = shys_m5_dial_ns.class_('ShysM5Dial', cg.Component)


CONFIG_SCHEMA = cv.Schema({
    cv.GenerateID(): cv.declare_id(ShysM5Dial),
    cv.Optional(CONF_NAME, default=DEFAULT_NAME): cv.string,

    cv.Optional(CONF_SCREEN_OFF_TIME, default=DEFAULT_SCREEN_OFF_TIME): cv.int_range(0, 999999),
    cv.Optional(CONF_SCREENSAVER, default=DEFAULT_SCREENSAVER): cv.one_of(*SCREENSAVER, lower=True),
    cv.Optional(CONF_LONG_PRESS_DURATION, default=DEFAULT_LONG_PRESS_DURATION): cv.int_range(0, 5000),
    cv.Optional(CONF_SEND_VALUE_DELAY, default=DEFAULT_SEND_VALUE_DELAY): cv.int_range(0, 999999),
    cv.Optional(CONF_SEND_VALUE_LOCK, default=DEFAULT_SEND_VALUE_LOCK): cv.int_range(0, 999999),
    cv.Optional(CONF_ROTARY_STEP_WIDTH, default=DEFAULT_ROTARY_STEP_WIDTH): cv.int_range(0, 100),
    cv.Optional(CONF_FONT, default=DEFAULT_FONT): cv.string,
    cv.Optional(CONF_FONT_FACTOR, default=DEFAULT_FONT_FACTOR): cv.float_range(0.1, 10.0),
    cv.Optional(CONF_DISPLAY_ROTATE, default=DEFAULT_CONF_DISPLAY_ROTATE): cv.int_range(0, 7),
    
    cv.Required(CONF_TIME_COMPONENT): cv.use_id(time),

    cv.Optional(CONF_DEVICES, default=dict()): cv.All(dict({
    
        cv.Optional(CONF_DEVICE_LIGHTS, default=[]): cv.ensure_list(dict({
            cv.Required(CONF_DEVICE_ENTRY_ID): cv.string,
            cv.Required(CONF_DEVICE_ENTRY_NAME): cv.string,
            cv.Optional(CONF_BACKGROUND_COLOR): background_color,

            cv.Optional(CONF_DEVICE_MODES, default=dict()): cv.All(dict({
                cv.Optional(CONF_DEVICE_LIGHT_RGB_MODE, default=dict()): cv.All(dict({
                    cv.Optional(CONF_DEVICE_MODE_ENABLE, default=False): cv.boolean,
                    cv.Optional(CONF_ROTARY_STEP_WIDTH): cv.int_range(1, 100)
                })),

                cv.Optional(CONF_DEVICE_LIGHT_DIMM_MODE, default=dict()): cv.All(dict({
                    cv.Optional(CONF_DEVICE_MODE_ENABLE, default=False): cv.boolean,
                    cv.Optional(CONF_ROTARY_STEP_WIDTH): cv.int_range(1, 100),
                    cv.Optional(CONF_DEVICE_MODE_DIMM_MIN_BRIGHTNESS): cv.int_range(1, 100),
                    cv.Optional(CONF_DEVICE_MODE_DIMM_MAX_BRIGHTNESS): cv.int_range(1, 100)
                })),

                cv.Optional(CONF_DEVICE_LIGHT_WHITE_MODE, default=dict()): cv.All(dict({
                    cv.Optional(CONF_DEVICE_MODE_ENABLE, default=False): cv.boolean,
                    cv.Optional(CONF_ROTARY_STEP_WIDTH): cv.int_range(1, 500),
                    cv.Optional(CONF_DEVICE_MODE_WHITE_MIN_KELVIN, default=DEFAULT_WHITE_MIN_KELVIN): cv.int_range(1000, 10000),
                    cv.Optional(CONF_DEVICE_MODE_WHITE_MAX_KELVIN, default=DEFAULT_WHITE_MAX_KELVIN): cv.int_range(1000, 10000)                    
                }))
               
            }))
        })),


        cv.Optional(CONF_DEVICE_CLIMATES, default=[]): cv.ensure_list(dict({
            cv.Required(CONF_DEVICE_ENTRY_ID): cv.string,
            cv.Required(CONF_DEVICE_ENTRY_NAME): cv.string,
            cv.Optional(CONF_BACKGROUND_COLOR): background_color,

            cv.Optional(CONF_DEVICE_MODES, default=dict()): cv.All(dict({
                cv.Optional(CONF_DEVICE_CLIMATE_TEMP_MODE, default=dict()): cv.All(dict({
                    cv.Optional(CONF_ROTARY_STEP_WIDTH, default=DEFAULT_CLIMATE_ROTARY_STEP_WIDTH): cv.int_range(1, 500),
                    cv.Optional(CONF_DEVICE_MODE_TEMP_MIN_TEMP, default=DEFAULT_WHITE_MIN_TEMP): cv.int_range(0, 500),
                    cv.Optional(CONF_DEVICE_MODE_TEMP_MAX_TEMP, default=DEFAULT_WHITE_MAX_TEMP): cv.int_range(0, 500)
                })),

                cv.Optional(CONF_DEVICE_CLIMATE_FAN_MODE, default=dict()): cv.All(dict({
                    cv.Optional(CONF_DEVICE_CLIMATE_FAN_MODES, default=[]): cv.ensure_list(cv.string),
                    cv.Optional(CONF_ROTARY_STEP_WIDTH, default=1): cv.int_range(1, 5)                  
                }))

            }))
            
        })),


        cv.Optional(CONF_DEVICE_COVER, default=[]): cv.ensure_list(dict({
            cv.Required(CONF_DEVICE_ENTRY_ID): cv.string,
            cv.Required(CONF_DEVICE_ENTRY_NAME): cv.string,
            cv.Optional(CONF_BACKGROUND_COLOR): background_color,

            cv.Optional(CONF_DEVICE_MODES, default=dict()): cv.All(dict({
                cv.Optional(CONF_DEVICE_COVER_POSITION_MODE, default=dict()): cv.All(dict({
                    cv.Optional(CONF_ROTARY_STEP_WIDTH): cv.int_range(1, 500),
                }))
            }))
        })),


        cv.Optional(CONF_DEVICE_SWITCH, default=[]): cv.ensure_list(dict({
            cv.Required(CONF_DEVICE_ENTRY_ID): cv.string,
            cv.Required(CONF_DEVICE_ENTRY_NAME): cv.string,
            cv.Optional(CONF_BACKGROUND_COLOR): background_color,
        })),


        cv.Optional(CONF_DEVICE_FAN, default=[]): cv.ensure_list(dict({
            cv.Required(CONF_DEVICE_ENTRY_ID): cv.string,
            cv.Required(CONF_DEVICE_ENTRY_NAME): cv.string,
            cv.Optional(CONF_BACKGROUND_COLOR): background_color,

            cv.Optional(CONF_DEVICE_MODES, default=dict()): cv.All(dict({
                cv.Optional(CONF_DEVICE_FAN_SPEED_MODE, default=dict()): cv.All(dict({
                    cv.Optional(CONF_ROTARY_STEP_WIDTH): cv.int_range(1, 100),
                    cv.Optional(CONF_CHANGEABLE_DIRECTION, default=False): cv.boolean
                }))
            }))
        })),


        cv.Optional(CONF_DEVICE_MEDIA_PLAYER, default=[]): cv.ensure_list(dict({
            cv.Required(CONF_DEVICE_ENTRY_ID): cv.string,
            cv.Required(CONF_DEVICE_ENTRY_NAME): cv.string,
            cv.Optional(CONF_BACKGROUND_COLOR): background_color,

            cv.Optional(CONF_DEVICE_MODES, default=dict()): cv.All(dict({
                cv.Optional(CONF_DEVICE_MEDIA_PLAYER_PLAY_MODE , default=dict()): cv.All(dict({
                    cv.Optional(CONF_ROTARY_STEP_WIDTH): cv.int_range(1, 100)
                })),

                cv.Optional(CONF_DEVICE_MEDIA_PLAYER_SOURCE_MODE , default=dict()): cv.All(dict({
                    cv.Optional(CONF_ROTARY_STEP_WIDTH, default=DEFAULT_MEDIA_PLAYER_ROTARY_STEP_WIDTH): cv.int_range(1, 100),
                    cv.Optional(CONF_MEDIA_PLAYER_SOURCES, default=[]): cv.ensure_list(dict({
                        cv.Required(CONF_NAME): cv.string,
                        cv.Required(CONF_CONTENT_ID): cv.string,
                        cv.Required(CONF_CONTENT_TYPE): cv.string,
                    }))
                })),
            }))
        })),


        cv.Optional(CONF_DEVICE_LOCK, default=[]): cv.ensure_list(dict({
            cv.Required(CONF_DEVICE_ENTRY_ID): cv.string,
            cv.Required(CONF_DEVICE_ENTRY_NAME): cv.string,
            cv.Optional(CONF_BACKGROUND_COLOR): background_color,

            cv.Optional(CONF_DEVICE_MODES, default=dict()): cv.All(dict({
                cv.Optional(CONF_DEVICE_LOCK_MODE, default=dict()): cv.All(dict({
                    cv.Optional(CONF_ROTARY_STEP_WIDTH, default=DEFAULT_LOCK_ROTARY_STEP_WIDTH): cv.int_range(1, 2),
                    cv.Optional(CONF_DEVICE_LOCK_OPEN_ON_BUTTON, default=False): cv.boolean
                }))
            }))
        })),


        cv.Optional(CONF_DEVICE_NUMBER, default=[]): cv.ensure_list(dict({
            cv.Required(CONF_DEVICE_ENTRY_ID): cv.string,
            cv.Required(CONF_DEVICE_ENTRY_NAME): cv.string,
            cv.Optional(CONF_BACKGROUND_COLOR): background_color,

            cv.Optional(CONF_DEVICE_MODES, default=dict()): cv.All(dict({
                cv.Optional(CONF_DEVICE_NUMBER_MODE, default=dict()): cv.All(dict({
                    cv.Optional(CONF_ROTARY_STEP_WIDTH): cv.int_range(1, 500),
                    cv.Optional(CONF_DEVICE_NUMBER_UNIT): cv.string,
                }))
            }))
        })),


        cv.Optional(CONF_DEVICE_TIMER, default=[]): cv.ensure_list(dict({
            cv.Required(CONF_DEVICE_ENTRY_ID): cv.string,
            cv.Required(CONF_DEVICE_ENTRY_NAME): cv.string,
            cv.Optional(CONF_BACKGROUND_COLOR): background_color,

            cv.Optional(CONF_DEVICE_MODES, default=dict()): cv.All(dict({
                cv.Optional(CONF_DEVICE_TIMER_MODE, default=dict()): cv.All(dict({
                    cv.Optional(CONF_ROTARY_STEP_WIDTH): cv.int_range(1, 500),
                }))
            }))
        })),


    }))

}).extend(cv.COMPONENT_SCHEMA)


async def to_code(config):
    try:
        from esphome.components.esp32 import include_builtin_idf_component

        # M5GFX@0.3.1 (Bus_EPD) needs esp_lcd; Bus_Parallel8 needs driver.
        # Required for ESPHome 2026.2+ / IDF 6.1 (see shys-m5-dial.yaml).
        include_builtin_idf_component("driver")
        include_builtin_idf_component("esp_lcd")
    except ImportError:
        pass

    # Registry M5Unified@0.3.1 + in-repo isfinite patch (no SHYS M5Unified fork).
    # PlatformIO: extra_scripts. Native ESP-IDF: copy_files hook + CMake patch
    # (extra_scripts are ignored under native IDF).
    from .patch_m5unified_isfinite import install_native_hooks

    install_native_hooks(log_prefix="[shys_m5_dial]")
    patch_script = Path(__file__).resolve().parent / "pio_patch_m5unified_isfinite.py"
    cg.add_platformio_option("extra_scripts", [f"pre:{patch_script}"])

    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)

    if CONF_SCREEN_OFF_TIME in config:
        screenOffTime = config[CONF_SCREEN_OFF_TIME]
        cg.add(var.setScreenOffTime(screenOffTime))

    if CONF_SCREENSAVER in config:
        screensaver = config[CONF_SCREENSAVER]
        cg.add(var.setScreensaver(screensaver))

    if CONF_LONG_PRESS_DURATION in config:
        longPressDuration = config[CONF_LONG_PRESS_DURATION]
        cg.add(var.setLongPressDuration(longPressDuration))

    if CONF_SEND_VALUE_DELAY in config:
        apiSendDelay = config[CONF_SEND_VALUE_DELAY]
        cg.add(var.setApiSendDelay(apiSendDelay))

    if CONF_SEND_VALUE_LOCK in config:
        apiSendLock = config[CONF_SEND_VALUE_LOCK]
        cg.add(var.setApiSendLock(apiSendLock))

    if CONF_ROTARY_STEP_WIDTH in config:
        rotaryStepWidth = config[CONF_ROTARY_STEP_WIDTH]
        cg.add(var.setRotaryStepWidth(rotaryStepWidth))

    if CONF_FONT in config:
        fontname = config[CONF_FONT]
        cg.add(var.setFontName(fontname))

    if CONF_FONT_FACTOR in config:
        fontfactor = config[CONF_FONT_FACTOR]
        cg.add(var.setFontFactor(fontfactor))

    if CONF_DISPLAY_ROTATE in config:
        displayRotate = config[CONF_DISPLAY_ROTATE]
        cg.add(var.setDisplayRotation(displayRotate))

    if CONF_TIME_COMPONENT in config:
        time_component = await cg.get_variable(config[CONF_TIME_COMPONENT])
        cg.add(var.setTimeComponent(time_component))



    if CONF_DEVICES in config:
        confDevices = config[CONF_DEVICES]

        # Devices are registered in YAML key order, then list order inside a
        # type. That is the boot screen and the rotary/swipe cycle. Configs
        # that list the types in the historical order (lights, climates,
        # covers, switches, fans, media_player, lock, number, timer) stay the
        # same. Put a type earlier in the YAML to show it first.
        device_adders = {
            CONF_DEVICE_LIGHTS: var.addLight,
            CONF_DEVICE_CLIMATES: var.addClimate,
            CONF_DEVICE_COVER: var.addCover,
            CONF_DEVICE_SWITCH: var.addSwitch,
            CONF_DEVICE_FAN: var.addFan,
            CONF_DEVICE_MEDIA_PLAYER: var.addMediaPlayer,
            CONF_DEVICE_LOCK: var.addLock,
            CONF_DEVICE_NUMBER: var.addNumber,
            CONF_DEVICE_TIMER: var.addTimer,
        }
        for device_key, entries in confDevices.items():
            adder = device_adders.get(device_key)
            if adder is None or not entries:
                continue
            for entry in entries:
                modes = "{}"
                if CONF_DEVICE_MODES in entry:
                    modes = json.dumps(entry[CONF_DEVICE_MODES])
                color = entry.get(CONF_BACKGROUND_COLOR, -1)
                cg.add(adder(
                    entry[CONF_DEVICE_ENTRY_ID],
                    entry[CONF_DEVICE_ENTRY_NAME],
                    modes,
                    color,
                ))
