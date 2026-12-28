# Security

## Supported versions

Fixes go into the latest release and the latest pre-release. Older versions are not updated.

## Reporting a vulnerability

Report it in private: in the [Security tab](https://github.com/charliejgallo/DOMCOM-SmartIR/security) of the repository, choose *Report a vulnerability*. Do not open a public issue for it.

Say which version you use, what happens and how to reproduce it. If it takes a device file to reproduce it, attach the file.

## What is in scope

- The integration, in `custom_components/smartir`.
- The tools, in `tools`.
- The device files. A file that makes Home Assistant misbehave counts: one that hangs it, stops it from starting, or makes it do anything other than send a signal. That includes a file that a user could copy into `custom_codes`.

A code that only does the wrong thing on the equipment is not a security problem. Use the issue form *Wrong or missing code* for it.

Home Assistant, the transmitters and their integrations have their own projects.

## Threat model

The integration is installed by the administrator of a Home Assistant. The device files are data from the community, received through pull requests and through the sync with the original project, so they are not trusted: a file must only decide the content of a signal. The service, the entity, the MQTT topic and the host come from the configuration. The tools are run by a developer on their own computer. Section 6 of the [audit of 3.0.0-beta.6](docs/AUDIT-3.0.0-beta.6.md#6-security) has what was checked and what was found.
