# MidnightBeam for Home Assistant — Project Status

## Phase 1: early integration prototype

The user requested implementation after the audit. A local prototype now has manual configuration, reauthentication, an async REST client, a shared polling coordinator, three numbers and a filter switch per config entry, a bundled card with device selector and per-entry preset action, and redacted diagnostics. It is not production-ready and has not been loaded into Home Assistant.

The original MidnightBeam icon and its upstream MIT license are included in the integration's brand directory. Its appearance in Home Assistant has not been verified.

## Initial real-device feedback

- The user installed the alpha integration, added a TV and confirmed the native controls work.
- The user reported that a 57% setting in Home Assistant appeared as 55% in the TV interface. Upstream source shows its TV slider displays in 5% increments, but the actual API state for this case has not been checked.
- After refreshing the browser, the MidnightBeam card appeared in the card picker. Card device selection, controls and presets have not yet been confirmed by the user.
- The user attempted QR pairing from integration setup and found only a paste field. A camera-enabled setup flow has now been developed locally but has not been published or verified on the user's device.
- Multi-TV isolation, reconnection, HACS update behavior and real-device automated scenarios are not yet verified.

## Documentation update

- Expanded the English README with installation and setup buttons, prerequisites, pairing, card usage, limitations, privacy and attribution.
- The HACS button opens the custom repository; a separate My Home Assistant button starts setup after installation and restart. Documentation is in English.
- Links follow the documented My Home Assistant formats. Actual redirection, HACS installation and the scanner fix have not been verified end-to-end in the user's instance.
- Added a screenshot and animated GIF captured from the card in a local demonstration using simulated values and placeholder icons. These do not show the user's Home Assistant instance or a live television.
- Documented optional manual card YAML using a generic Home Assistant device ID placeholder.

## Pairing development

- Added a four-digit PIN exchange, manual host fallback, mDNS discovery registration and clear PIN/closed/locked errors. The PIN is sent once per user submission and never retried automatically.
- Added a configuration flow that accepts a QR link scanned externally and extracts host, port and key without storing the link itself. The card editor also offers camera-based QR scanning for administrators in secure contexts with BarcodeDetector support; unsupported browsers use the external scan and paste flow. The scanned link is sent transiently to the server config flow and is not stored in card configuration.
- Eight mocked API and QR-parser tests and the JavaScript config-flow simulation passed. Camera scanning, pairing, discovery and the configuration UI have not been tested in Home Assistant or with a television. Address-based duplicate detection and DHCP changes remain limitations.

## Scanner inside integration setup

- Added an external camera step accessible from the integration setup menu. It uses an expiring, single-use capability to associate a scan with the initiating flow, without placing the pairing link in the URL. The scanner requires a secure context and browser BarcodeDetector support.
- Fourteen local Python tests, simulated scanner flows and JavaScript syntax checks passed. The callback is unauthenticated but requires an expiring, single-use capability. The external flow, callback, camera and Home Assistant Companion behavior remain unverified on real hardware.
- User reported that v0.2.1 aborts before opening the camera with scan_requires_https, while Hebrew menu labels are missing. A local fix uses and validates the current frontend HTTPS origin, adds Hebrew translations, and serves scanner JavaScript separately. Sixteen local Python tests and a simulated camera flow pass. The fix is not yet tested on the user's server or phone.

Address-based duplicate detection does not follow DHCP changes or detect the same TV at different addresses. API limits and auth behavior still need source and hardware verification. Discovery, reconfiguration, editor display options, runtime integration tests and full documentation are pending. `hacs.json` is present but HACS installation is untested.

Validation: Python compilation, JavaScript syntax check and JSON parsing passed. Initial native controls were confirmed by the user on one TV; subsequent scanner and discovery changes remain unverified on Home Assistant and hardware.

Pre-publication audit: Gitleaks found no secrets in the working files or the two existing commits; Bandit reported no findings. The original local test environment's aiohttp 3.13.5 has known vulnerabilities and is not a valid target baseline. The official Home Assistant Core 2026.12.2 manifest pins aiohttp 3.14.5 and yarl 1.25.1; pip-audit reported no known vulnerabilities in those two pinned versions. This derives from the official manifest and does not inspect the user's server directly. HTTP redirects were disabled to protect the pairing header. Tests use mocks and do not establish production safety.

MidnightBeam for Home Assistant is an independent, unofficial integration built for the original MidnightBeam Android TV application created by MadeinTaly.

Special thanks to MadeinTaly for developing and maintaining the original MidnightBeam project that makes this integration possible.

Original project: https://github.com/MadeinTaly/midnightbeam

## Findings

- The supplied Downloads/MidnightBeam folder contains four files, but all four start with a ChatGPT HTML document and are 881,424 bytes. The files named .js and .yaml are not usable source files. The running Home Assistant installation may still contain the correct versions; they have not been inspected.
- Two subsequently supplied files are genuine source: a 3,677-byte YAML package and an 8,204-byte JavaScript card. The YAML polls state every 10 seconds, stores the key via !secret, has three number entities and a filter switch, and contains a private IP address. Do not publish it unredacted.
- The supplied JS uses preview() rather than updatePreview(). The user confirmed that renaming the method and its calls is the only difference from the working version. A reconstructed reference copy is at reference/midnightbeam-card.js; it has not been compared byte-for-byte with the server. Its presets hardcode rest_command.midnightbeam_set.
- The existing behavior was described in the previous conversation, not verified from source or tested in this audit.
- Upstream documents local HTTP on port 8765, X-Key authentication, GET /api/info and /api/state, POST /api/set, PIN pairing through POST /api/pair, and mDNS service _midnightbeam._tcp when Phone remote is enabled. See https://github.com/MadeinTaly/midnightbeam
- Upstream documents clamped as an Android overlay opacity limitation. Exact ranges, blocked semantics, stable identifiers, version compatibility and error responses require source-level verification.
- The existing public repository has README and MIT license. Its README currently contains attribution, but not the exact required acknowledgement. No remote changes were made during this audit.

## Proposed architecture

One config entry and async API client per television, with a coordinator sharing state between switch and number entities. Config flow supports validated manual configuration and verified Zeroconf discovery. Keep credentials in config entries and redact diagnostics. Adapt the existing card after recovering its real source, resolve entities per device, and use a server-side action for atomic per-device presets if supported. Investigate supported frontend distribution before choosing a packaging method.

## Checklist

- [x] Inspect supplied files and upstream documentation.
- [x] Inspect supplied YAML and JS; reconstruct the JS reference with the user's confirmed rename. Keep the YAML private because it contains a private address.
- [ ] Compare reconstructed JS against the server version when available.
- [ ] Verify source-level API ranges, errors, identifiers, version behavior and blocked semantics.
- [ ] Review architecture before implementation.
- [ ] Validate config flow, coordinator, entities and reconnect behavior inside Home Assistant.
- [ ] Verify independent devices and discovery with available hardware.
- [ ] Migrate existing card and visual editor; test preset isolation.
- [ ] Add HACS metadata, documentation, required attribution, license notices and validation.
- [ ] Run automated tests and separately record real-device tests.
- [ ] Review security and release package before seeking release approval.

## Tests and limitations

The user confirmed initial native controls on one TV. The new camera flow has only been simulated locally and has not been tested in Home Assistant or on hardware. The installed MidnightBeam version is not yet known.
