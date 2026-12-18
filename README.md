# MidnightBeam for Home Assistant

MidnightBeam for Home Assistant is an independent, unofficial integration built for the original MidnightBeam Android TV application created by MadeinTaly.

Special thanks to MadeinTaly for developing and maintaining the original MidnightBeam project that makes this integration possible.

[Original MidnightBeam project](https://github.com/MadeinTaly/midnightbeam). This project is not affiliated with or endorsed by its developer.

## Development status

Early development: the integration is not a tested or released integration. Manual configuration, basic filter controls, reauthentication, a bundled card, a device selector and per-entry presets have been implemented but have not been validated against Home Assistant or a TV. Automatic discovery and some editor options remain to be completed. Do not replace an existing working setup with this prototype.

## Testing installation

Once this repository is published, add it in HACS as a custom integration repository and install it, or copy `custom_components/midnightbeam` into the corresponding Home Assistant configuration folder. Restart Home Assistant, then add MidnightBeam under Settings → Devices & Services and enter the TV's host, port and pairing key. Add the MidnightBeam card from the dashboard card picker and select the device. The bundled module is registered by the integration; reload the browser if necessary. These instructions are provisional and have not been tested with HACS or Home Assistant.

The API and controls operate locally. Do not put pairing keys in dashboard configuration or issue reports. A television must have Phone remote enabled. The switch controls the filter, not television power. Presets can be invoked by the `midnightbeam.apply_preset` action with a configuration entry ID and one of `day`, `evening`, or `night`.

The prototype identifies devices by host and port, so a changed address or two different hostnames for the same TV can result in duplicate entries. Automatic discovery and reconfiguration are not implemented. The card's editor currently selects the device only. No supported application or Home Assistant versions have been established by testing.

## Licensing

The existing GitHub repository is licensed under MIT. Preserve upstream copyright and license notices if upstream code or assets are incorporated. The original project is available at the link above.
