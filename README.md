# ovos-ui-enclosure-protocol

<!-- agent-hint
covers: what the library is, the install command, one listener example
source: ovos_ui_enclosure_protocol/listener.py, ovos_ui_enclosure_protocol/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This library is the listener side of the [OpenVoiceOS](https://github.com/OpenVoiceOS) enclosure protocol.
An enclosure plugin gives `EnclosureProtocolListener` a messagebus client and one function for each event that its hardware shows.
The events are the `enclosure.*` commands (LED eyes, mouth display, system) and seven speech and audio events.

## Install

```bash
uv pip install --prerelease=allow ovos-ui-enclosure-protocol
```

The `--prerelease=allow` flag is necessary because the stable release on PyPI has a different API.
In that release, a plugin inherits the listener class. These pages describe the callback API of the prereleases.

The package does not install a messagebus client. The plugin supplies one.

## Example

```python
from ovos_ui_enclosure_protocol import EnclosureProtocolListener


class MyEnclosure:
    def __init__(self, bus):
        self.listener = EnclosureProtocolListener(
            bus=bus,
            on_eyes_color=self.set_eye_color,
            on_record_begin=self.show_listening,
        )

    def set_eye_color(self, message):
        r, g, b = message.data["r"], message.data["g"], message.data["b"]
        print("eye color", r, g, b)

    def show_listening(self, message):
        print("listening")

    def shutdown(self):
        self.listener.shutdown()
```

The listener ignores an event that has no callback.
The mouth animation callbacks, such as `on_talk`, run only while mouth events are active. Mouth events are inactive at the start.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Write an enclosure listener](docs/listener.md) | The steps, the methods and the relation to `PHALPlugin` |
| [Message contract](docs/enclosure-protocol.md) | Each callback, its bus topic, its data and the method that sends it |
| [OVOS technical manual: GUI protocol](https://openvoiceos.github.io/beta-technical-manual/gui-protocol/) | Where the enclosure protocol sits among the display messages |

## License

[Apache-2.0](LICENSE)
