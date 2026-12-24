# Write an enclosure listener

<!-- agent-hint
covers: how to construct EnclosureProtocolListener, its methods, mouth event gating, relation to PHALPlugin
source: ovos_ui_enclosure_protocol/listener.py
generated: no
verify: python3 docs/check_examples.py
see: enclosure-protocol.md
-->

This page shows how a hardware plugin receives enclosure events with `EnclosureProtocolListener`.
The plugin holds a listener object. It does not inherit the class.

## Example

```python
from ovos_ui_enclosure_protocol import EnclosureProtocolListener


class MouthEnclosure:
    def __init__(self, bus):
        self.listener = EnclosureProtocolListener(
            bus=bus,
            on_talk=self.animate_mouth,
            on_text=self.scroll_text,
        )
        self.listener.activate_mouth_events()

    def animate_mouth(self, message):
        print("talk animation")

    def scroll_text(self, message):
        print("text", message.data["text"])

    def shutdown(self):
        self.listener.shutdown()
```

## Steps

1. Get a connected messagebus client. The listener calls only its `on(topic, handler)` and `remove(topic, handler)` methods.

2. Construct the listener with `bus` and one `on_*` keyword argument for each event that the hardware shows.

3. Give each callback one argument, the bus message. The data keys are in the [message contract](enclosure-protocol.md).

4. If the hardware has a mouth animation, call `activate_mouth_events()`.

5. Call `shutdown()` when the plugin stops.

With a `bus` argument, the constructor subscribes at once.
Without one, call `set_bus(bus)` later.

The listener subscribes to all its topics, also to the topics that have no callback.
An event with no callback does nothing.

## Mouth events

Six callbacks animate the mouth: `on_talk`, `on_think`, `on_listen`, `on_smile`, `on_viseme` and `on_viseme_list`.
They run only while mouth events are active. Mouth events are inactive at the start.

These two actions activate mouth events:

- A call to `activate_mouth_events()`.
- The bus message `enclosure.mouth.events.activate`.

`deactivate_mouth_events()` and `enclosure.mouth.events.deactivate` stop them.
The display callbacks `on_text`, `on_display`, `on_display_reset` and `on_weather_display` run in both states.

## Methods

| Method | Effect |
| :--- | :--- |
| `set_bus(bus)` | Stores the bus and subscribes |
| `set_callback(name, callback)` | Sets or replaces the callback of one `on_*` name. `None` removes it. An unknown name raises `KeyError` |
| `register()` | Subscribes to the enclosure commands and to the speech and audio events |
| `shutdown()` | Removes the subscriptions of `register()` |
| `register_enclosure_namespace()` | Subscribes to the `enclosure.*` commands only |
| `shutdown_enclosure_namespace()` | Removes the `enclosure.*` subscriptions |
| `register_core_events()` | Subscribes to the speech and audio events only |
| `shutdown_core_events()` | Removes the speech and audio subscriptions |
| `activate_mouth_events()` | Lets the mouth animation callbacks run |
| `deactivate_mouth_events()` | Stops the mouth animation callbacks |
| `mouth_events_active` | Property: `True` while mouth events are active |

The constructor and `set_bus()` call `register()`, so the plugin does not call it.
`set_bus()` does not remove the subscriptions on an earlier bus. Call `shutdown()` first.
The `register` and `shutdown` methods need a bus.

To subscribe to one group only, construct the listener without a bus. Then set `listener.bus` and call the method of that group.

The class attributes `CORE_EVENTS` and `ENCLOSURE_EVENTS` map each callback name to its bus topic and its gate flag.

## Relation to PHALPlugin

`PHALPlugin` from [`ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-plugin-manager) subscribes to the `enclosure.*` topics itself and calls its own `on_*` methods.
A plugin that inherits `PHALPlugin` does not need this library for those topics.
[`ovos-PHAL-plugin-mk1`](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk1), the Mark 1 plugin, inherits `PHALPlugin` and does not use this library.

The two classes differ:

- `PHALPlugin` activates mouth events when it starts. The listener does not.
- `PHALPlugin` subscribes to the legacy speech and audio names, such as `speak`. The listener subscribes to the `ovos.*` names.

---
[Home](index.md) · [Next →](enclosure-protocol.md)
