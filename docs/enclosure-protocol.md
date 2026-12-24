# Message contract

<!-- agent-hint
covers: each listener callback with its bus topic and data, the EnclosureAPI method that sends it, viseme codes
source: ovos_ui_enclosure_protocol/listener.py; data and methods from ovos_gui_api_client/enclosure.py
generated: no
verify: python3 docs/check_examples.py
see: listener.md
-->

This page lists the bus messages that `EnclosureProtocolListener` receives.

The protocol has two sides. A producer sends a command, and a listener drives the hardware.
The producer class is `EnclosureAPI` in [`ovos-gui-api-client`](https://github.com/OpenVoiceOS/ovos-gui-api-client).
The listener class is in this library.

## Speech and audio events

| Callback | Topic | `SpecMessage` member | Event |
| :--- | :--- | :--- | :--- |
| `on_record_begin` | `ovos.listener.record.started` | `LISTENER_RECORD_STARTED` | Voice command capture starts |
| `on_record_end` | `ovos.listener.record.ended` | `LISTENER_RECORD_ENDED` | Voice command capture ends |
| `on_sleep` | `ovos.listener.sleep` | `LISTENER_SLEEP` | Sleep mode starts |
| `on_awoken` | `ovos.listener.awoken` | `LISTENER_AWOKEN` | Sleep mode ends |
| `on_audio_output_start` | `ovos.audio.output.started` | `AUDIO_OUTPUT_STARTED` | Audio output starts |
| `on_audio_output_end` | `ovos.audio.output.ended` | `AUDIO_OUTPUT_ENDED` | Audio output ends |
| `on_speak` | `ovos.utterance.speak` | `SPEAK` | A sentence to speak, for hardware that does not use visemes |

The `SpecMessage` class is in [`ovos-spec-tools`](https://github.com/OpenVoiceOS/ovos-spec-tools).
Its `MIGRATION_MAP` pairs each of these topics with a legacy name, for example `speak` with `ovos.utterance.speak`.

The listener subscribes only to the `ovos.*` names.
A component that sends a legacy name reaches the callback only when the bus client translates the name.
`ovos-bus-client` translates from version 2.3.0a1, and the `websocket.modernize` config key (default `true`) controls this.
The 1.x versions do not translate.

## System commands

| Callback | Topic | Data | `EnclosureAPI` method |
| :--- | :--- | :--- | :--- |
| `on_reset` | `enclosure.reset` | none | `reset()` |
| `on_no_internet` | `enclosure.notify.no_internet` | not defined | none |
| `on_system_reset` | `enclosure.system.reset` | none | `system_reset()` |
| `on_system_mute` | `enclosure.system.mute` | none | `system_mute()` |
| `on_system_unmute` | `enclosure.system.unmute` | none | `system_unmute()` |
| `on_system_blink` | `enclosure.system.blink` | `times` | `system_blink(times)` |

## Eye commands

| Callback | Topic | Data | `EnclosureAPI` method |
| :--- | :--- | :--- | :--- |
| `on_eyes_on` | `enclosure.eyes.on` | none | `eyes_on()` |
| `on_eyes_off` | `enclosure.eyes.off` | none | `eyes_off()` |
| `on_eyes_blink` | `enclosure.eyes.blink` | `side`: `r`, `l` or `b` (both) | `eyes_blink(side)` |
| `on_eyes_narrow` | `enclosure.eyes.narrow` | none | `eyes_narrow()` |
| `on_eyes_look` | `enclosure.eyes.look` | `side`: `r`, `l`, `u`, `d` or `c` (crossed) | `eyes_look(side)` |
| `on_eyes_color` | `enclosure.eyes.color` | `r`, `g`, `b`: 0 to 255 | `eyes_color(r=255, g=255, b=255)` |
| `on_eyes_set_pixel` | `enclosure.eyes.setpixel` | `idx`, `r`, `g`, `b` | `eyes_setpixel(idx, r=255, g=255, b=255)` |
| `on_eyes_fill` | `enclosure.eyes.fill` | `percentage` | `eyes_fill(percentage)` |
| `on_eyes_brightness` | `enclosure.eyes.level` | `level`: 1 to 30 | `eyes_brightness(level=30)` |
| `on_eyes_volume` | `enclosure.eyes.volume` | `volume` | `eyes_volume(volume)` |
| `on_eyes_spin` | `enclosure.eyes.spin` | none | `eyes_spin()` |
| `on_eyes_timed_spin` | `enclosure.eyes.timedspin` | `length` in milliseconds, `None` for no end | `eyes_timed_spin(length)` |
| `on_eyes_reset` | `enclosure.eyes.reset` | none | `eyes_reset()` |

`EnclosureAPI` raises `ValueError` for a value outside these ranges:

- `idx`: 0 to 23. Pixels 0 to 11 are the right eye, and 12 to 23 are the left eye.

- `percentage`: 0 to 100. From 0 to 49 it fills the right eye, and from 50 it also covers the left eye.

- `volume`: 0 to 11.

It does not check the other values.

## Mouth animations (gated)

These callbacks run only while [mouth events](listener.md#mouth-events) are active.

| Callback | Topic | Data | `EnclosureAPI` method |
| :--- | :--- | :--- | :--- |
| `on_talk` | `enclosure.mouth.talk` | none | `mouth_talk()` |
| `on_think` | `enclosure.mouth.think` | none | `mouth_think()` |
| `on_listen` | `enclosure.mouth.listen` | none | `mouth_listen()` |
| `on_smile` | `enclosure.mouth.smile` | none | `mouth_smile()` |
| `on_viseme` | `enclosure.mouth.viseme` | `code`: a [viseme code](#viseme-codes) | none |
| `on_viseme_list` | `enclosure.mouth.viseme_list` | `start`, `visemes` | `mouth_viseme(start, viseme_pairs)` |

The producer also switches the gate: `activate_mouth_events()` sends `enclosure.mouth.events.activate`,
and `deactivate_mouth_events()` sends `enclosure.mouth.events.deactivate`.

## Mouth display and weather

| Callback | Topic | Data | `EnclosureAPI` method |
| :--- | :--- | :--- | :--- |
| `on_display_reset` | `enclosure.mouth.reset` | none | `mouth_reset()` |
| `on_text` | `enclosure.mouth.text` | `text` | `mouth_text(text="")` |
| `on_display` | `enclosure.mouth.display` | `img_code`, `xOffset`, `yOffset`, `clearPrev` | `mouth_display(img_code="", x=0, y=0, refresh=True)` |
| `on_weather_display` | `enclosure.weather.display` | `img_code`, `temp` | `weather_display(img_code, temp)` |

The weather `img_code` is 0 sunny, 1 partly cloudy, 2 cloudy, 3 light rain, 4 rain, 5 storm, 6 snow or 7 wind and mist.

## Messages that the listener does not receive

`EnclosureAPI` sends these messages too. A plugin that supports one of them subscribes to it itself.

| Topic | Data | `EnclosureAPI` method |
| :--- | :--- | :--- |
| `enclosure.active_skill` | `skill_id` | `register(skill_id="")`, marked as deprecated |
| `enclosure.mouth.display_image` | `img_path`, `xOffset`, `yOffset`, `invert`, `clearPrev` | `mouth_display_png(image_absolute_path, invert=False, x=0, y=0, refresh=True)` |
| `enclosure.eyes.rgb.get` | none | `get_eyes_color()`, `get_eyes_pixel_color(idx)` |

To support `get_eyes_color()`, a plugin answers `enclosure.eyes.rgb.get` with `enclosure.eyes.rgb` and the key `pixels`, a list of RGB values.
Without an answer, `get_eyes_color()` raises `TimeoutError`.

## Send a command

```bash
uv pip install ovos-gui-api-client
```

```python
from ovos_gui_api_client import EnclosureAPI

# bus: a connected messagebus client
enclosure = EnclosureAPI(bus=bus, skill_id="my.skill")
enclosure.eyes_color(r=0, g=128, b=255)
enclosure.mouth_text("hello")
```

`EnclosureAPI` makes each command from the message that the call stack holds, so the command keeps that context.
When the call stack holds no message, the context names `enclosure` as the destination and holds the `skill_id`.

## Viseme codes

`mouth_viseme(start, viseme_pairs)` sends pairs of a code and a cumulative end time.

| Code | Mouth shape for sounds like |
| :--- | :--- |
| 0 | `y`, `aa` |
| 1 | `aw` |
| 2 | `uh`, `r` |
| 3 | `th`, `sh` |
| 4 | no sound (neutral) |
| 5 | `f`, `v` |
| 6 | `oy`, `ao` |

---
[← Prev](listener.md) · [Home](index.md)
