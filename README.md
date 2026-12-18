# MidnightBeam for Home Assistant

MidnightBeam for Home Assistant is an independent, unofficial integration built for the original MidnightBeam Android TV application created by MadeinTaly.

Special thanks to MadeinTaly for developing and maintaining the original MidnightBeam project that makes this integration possible.

[Original MidnightBeam project](https://github.com/MadeinTaly/midnightbeam). This project is not affiliated with or endorsed by its developer.

## Development status

Early development: manual configuration, basic filter controls, reauthentication, a bundled card, a device selector and per-entry presets are available in the initial alpha. Discovery and new pairing methods are under development and have not been validated in Home Assistant or on a TV. Some editor options remain to be completed. Keep the existing working setup during testing.

## Testing installation

Once this repository is published, add it in HACS as a custom integration repository and install it, or copy `custom_components/midnightbeam` into the corresponding Home Assistant configuration folder. Restart Home Assistant, then add MidnightBeam under Settings → Devices & Services and enter the TV's host, port and pairing key. Add the MidnightBeam card from the dashboard card picker and select the device. The bundled module is registered by the integration; reload the browser if necessary. These instructions are provisional and have not been tested with HACS or Home Assistant.

The API and controls operate locally. Do not put pairing keys in dashboard configuration or issue reports. A television must have Phone remote enabled. The switch controls the filter, not television power. Presets can be invoked by the `midnightbeam.apply_preset` action with a configuration entry ID and one of `day`, `evening`, or `night`.

The prototype identifies devices by host and port, so a changed address or two different hostnames for the same TV can result in duplicate entries. Reconfiguration is not implemented. No supported application or Home Assistant versions have been established by testing.

### Pairing (unreleased development version)

Open **Phone remote → Pair a phone** on the TV. MidnightBeam can be suggested via mDNS under Devices & Services; select the discovered device and enter its four-digit code. Alternatively choose manual PIN pairing or paste the link obtained by scanning the TV's QR code. Do not share the link: it includes the pairing key.

The card editor also has **Scan QR and add TV** for Home Assistant administrators. It requests camera access only after the button is pressed and uses the browser's BarcodeDetector API; it requires a secure context and browser support. If unavailable, scan with a phone and use the scanned-link option in integration setup. The QR link is passed transiently to the server-side configuration flow and is not saved in the card configuration. Camera scanning, discovery and PIN pairing have not yet been tested in Home Assistant or with physical hardware.

## Licensing

The existing GitHub repository is licensed under MIT. Preserve upstream copyright and license notices if upstream code or assets are incorporated. The original project is available at the link above.
