---
name: Bug report
about: Something in the integration does not work as it should
title: ''
labels: bug
assignees: ""

---

A code that does the wrong thing, or that is missing, has its own form: *Wrong or missing code*.

**Versions**

- DOMCOM-SmartIR:
- Home Assistant:

**Device**

- Type (climate / media player / fan / light):
- Device code number:
- Transmitter (Infrared emitter, Broadlink, Xiaomi, MQTT, UFOR11, LOOKin, ESPHome or ZHA):
- Set up in the interface or in YAML:

If it is in YAML, paste its block here:

```yaml

```

**What happened**

**What you expected**

**Steps to reproduce**

1.
2.

**Debug log**

Turn on the debug log, reproduce the problem and paste the log below. Look through it before sharing it.

- Devices of the interface: in *Settings > Devices & services > DOMCOM-SmartIR*, choose *Enable debug logging* in the three-dot menu, reproduce the problem and disable it. Home Assistant downloads the log.
- Devices in YAML: add this to `configuration.yaml` and restart Home Assistant.

```yaml
logger:
  logs:
    custom_components.smartir: debug
```

```text

```

**Anything else**
