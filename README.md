# MidnightBeam for Home Assistant

Control the screen filter of a TV or projector running MidnightBeam from Home Assistant. This custom integration creates local controls and provides a dedicated dashboard card.

MidnightBeam for Home Assistant is an independent, unofficial integration built for the original MidnightBeam Android TV application created by MadeinTaly.

Special thanks to MadeinTaly for developing and maintaining the original MidnightBeam project that makes this integration possible.

**Original project:** [MadeinTaly/midnightbeam](https://github.com/MadeinTaly/midnightbeam). This integration is not affiliated with or endorsed by its developer.

## Card preview

The screenshot and animation show the card in a local demonstration with simulated values and placeholder icons. The current card interface shown here is in Hebrew; the screen preview is an illustration, not a live TV picture.

![MidnightBeam card screenshot in a local demonstration](docs/images/card-demo.png)

![Animated demonstration of the MidnightBeam card controls](docs/images/card-demo.gif)

## Install and set up

**1. Install with HACS** — opens this custom repository in HACS. Select **Download** there; the button does not install it automatically.

[![Open this repository in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=lior532&repository=midnightbeam-home-assistant&category=integration)

**2. Restart Home Assistant**, then start setup:

[![Add the integration to Home Assistant](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=midnightbeam)

The second button opens the setup flow only after the integration has been installed and Home Assistant restarted. My Home Assistant may ask you to select your own instance.

## Before you start

- Home Assistant with [HACS](https://hacs.xyz/) installed, or access to its configuration directory for manual installation.
- A TV or projector running the [original MidnightBeam Android TV application](https://github.com/MadeinTaly/midnightbeam), with **Phone remote** enabled.
- Network connectivity from Home Assistant to the device. The documented default remote port is `8765`.
- For camera pairing: a secure HTTPS connection to Home Assistant, camera permission, and a browser with `BarcodeDetector` support. PIN and manual key pairing do not require a camera.

## Installation

### HACS custom repository

1. Open the HACS button above. If prompted, add the repository as a custom repository of type **Integration**.
2. Open the MidnightBeam repository in HACS and choose **Download**.
3. Restart Home Assistant. Refresh the browser or app after restarting.
4. Open the setup button above, or navigate to **Settings → Devices & services → Add integration → MidnightBeam**.

If the button does not work, in HACS open the menu, select **Custom repositories**, enter `https://github.com/lior532/midnightbeam-home-assistant`, select **Integration**, and add it. Then open the repository and download it. [HACS custom repository documentation](https://www.hacs.dev/docs/faq/custom_repositories/)

### Manual installation

1. Download the [latest release source archive](https://github.com/lior532/midnightbeam-home-assistant/releases/latest) and extract it.
2. Copy the `custom_components/midnightbeam` folder into the `custom_components` directory of your Home Assistant configuration. The result must be `custom_components/midnightbeam/manifest.json` inside your configuration directory.
3. Restart Home Assistant and start setup using the button above or **Settings → Devices & services → Add integration**.

HACS download, manual installation and upgrades have not been independently verified end-to-end. Keep your existing working configuration while testing.

## Add a TV

On the TV, open MidnightBeam, enable **Phone remote**, and open **Pair a phone**. Keep the pairing screen open while you connect.

- **Four-digit code:** Choose PIN pairing, provide the device name, host and port, and enter the four digits displayed on the TV. A discovered device may also appear in **Devices & services** when mDNS is available.
- **Scan QR code with camera:** Choose the camera option in the integration setup, open the camera screen, grant camera access, and point it at the code on the TV. Return to Home Assistant to finish. This flow requires HTTPS and browser support for `BarcodeDetector`; camera and Companion app behavior have not yet been verified on the user's devices.
- **Manual key:** Enter the host, port and existing pairing key if you already have it. A scanned-link option is also available, but the link contains the key and must be treated as a secret.

The camera flow was updated in v0.2.2 to recognize a secure frontend origin, but the user has not yet confirmed that this fixes the reported HTTPS error. Never post the QR code, pairing link, key, internal address or diagnostics without reviewing them for private information.

## Controls and dashboard card

Each configured device provides **Brightness**, **Warm filter**, **Color temperature** and **Screen filter** entities. The switch controls the filter, not the TV's physical power. The integration polls the local API approximately every 10 seconds and also refreshes after commands.

To add the card, edit a dashboard, select **Add card**, search for **MidnightBeam**, and choose the desired device in the visual editor. If the card is missing after installation, refresh the browser or restart Home Assistant, then try again. The card illustrates the filter effect; it is not a live TV image.

The card includes Day, Evening and Night presets. They target the selected configuration entry and enable the filter. Camera pairing is also offered from the card editor to administrators where supported. The card and these newer pairing features require further testing on real devices.

### Manual card YAML

The visual editor is the recommended way to select a TV. If you prefer a manual card, replace the placeholder with the Home Assistant **device ID** of the MidnightBeam device:

```yaml
type: custom:midnightbeam-card
device_id: YOUR_MIDNIGHTBEAM_DEVICE_ID
```

The device ID can be found at the end of the device page URL in Home Assistant. It is a Home Assistant device identifier, not the TV's IP address, pairing key, entity ID or integration entry ID. Do not publish your actual device ID in issues or screenshots. The card's visual editor fills this value automatically when you select a device.

### Multiple TVs

Add a separate integration entry for each TV, then select the appropriate device in each card. Duplicate detection currently uses host and port: a changed address or a second hostname for the same device may create a duplicate. Automatic address updates and reconfiguration are not implemented. Independent operation of multiple physical TVs has not yet been verified.

## Automations

The entities work with standard Home Assistant actions such as `number.set_value`, `switch.turn_on` and `switch.turn_off`. Choose the appropriate entity in the automation editor. The `midnightbeam.apply_preset` action accepts an integration configuration entry ID and `day`, `evening` or `night`; find the entry ID in Home Assistant before using it and do not substitute a device ID. This action has not yet been verified on real hardware.

## Troubleshooting

- **No device found:** Confirm Phone remote is enabled and the TV and Home Assistant can reach one another. mDNS may not pass between network segments; use manual host and PIN setup.
- **PIN rejected or pairing closed:** Open **Pair a phone** on the TV and enter the current four-digit code. Too many incorrect attempts can temporarily lock pairing; reopen the pairing screen as instructed by MidnightBeam.
- **Camera does not open:** Confirm HTTPS, camera permission, and browser `BarcodeDetector` support. If the browser does not support it, use PIN pairing. The scanner must be tested on the specific browser and Companion app.
- **Card not listed:** Refresh the browser/app after the restart; check that the integration is loaded. The card's automatic loading is not yet verified across all dashboard configurations.
- **Values differ slightly from the TV:** The original TV interface uses 5% steps for brightness. A non-multiple of five may therefore display differently; the actual API value in that situation has not yet been verified on the user's TV.
- **Device unavailable:** Check the TV is awake, the original app and Phone remote are running, and the address has not changed. Entities should recover on a later poll when the API returns.

## Project status and privacy

Initial native controls were confirmed by the project owner on one TV. QR camera pairing, PIN discovery, HACS installation and multi-TV isolation have not been fully tested end-to-end. See [PROJECT_STATUS.md](PROJECT_STATUS.md) for current limitations.

The integration uses local HTTP and does not add cloud accounts or telemetry. Pairing keys are stored in Home Assistant configuration entries; they are not stored in card configuration. HTTP on the local network is not encrypted, so protect your network and do not share pairing codes or QR links.

## License and attribution

This repository uses the [MIT License](LICENSE). The original application icon is included with its [upstream copyright and MIT license](custom_components/midnightbeam/brand/UPSTREAM_LICENSE.txt); attribution is also in the [brand folder](custom_components/midnightbeam/brand/ATTRIBUTION.md).
