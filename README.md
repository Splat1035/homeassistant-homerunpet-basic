
# HomerunPET Home Assistant Integration

An independent vibe coded Home Assistant integration for HomerunPET automatic litter boxes.

This project is an early community release and has not yet been submitted to the official Home Assistant Integration Marketplace.

## Project Status

- Early community release
- Currently tested with the HomerunPET CS106
- Looking for testers with other HomerunPET models
- Contributions and pull requests are welcome
- Looking for an interested co-maintainer (I'm an AI viber at best)

## Features

- Monitor litter supply status
- Monitor waste bin status
- Detect waste drawer removal
- Detect top cover removal or incorrect installation
- Start a manual cleaning cycle
- Dispense 1–3 portions of litter
- Automatically discover HomerunPET families and supported devices
- Support multiple configured litter boxes

## Supported Devices

- HomerunPET CS106

Other HomerunPET models have not yet been confirmed as compatible.

## Installation

### Marketplace (Home Assistant 2026.11 or later)

1. Go to **Settings → Marketplace** and click **Add from link** in the top right corner.
2. Paste the link `https://github.com/Splat1035/homeassistant-homerunpet-basic` and select **Add**. Connect GitHub if prompted.
3. Select **Integration** as the type if asked.
4. Open **HomerunPET Basic** and select **Install**.
5. Restart Home Assistant if it asks you to.

## Configuration

The integration uses your HomerunPET account credentials to communicate with the HomerunPET cloud service.

During setup, the integration:

1. Authenticates with your HomerunPET account.
2. Retrieves the families associated with the account.
3. Discovers supported litter boxes.
4. Lets you select the device to add.

A dedicated HomerunPET account shared with the device is supported.

Each litter box is configured as its own Home Assistant device. Multiple supported litter boxes can be added.

## Entities

| Entity | Type | Description |
|---|---|---|
| Dome Litter | Binary sensor | Indicates litter supply status |
| Refill Tank | Binary sensor | Indicates refill tank status |
| Waste Bin | Binary sensor | Indicates waste bin status |
| Waste Drawer | Binary sensor | Detects waste drawer removal |
| Top Cover | Binary sensor | Detects top cover removal or incorrect installation |
| Clean | Button | Starts a manual cleaning cycle |
| Fill | Button | Dispenses one portion of litter |

Binary sensors indicate problem conditions when active.

### Fill Service

The integration also provides a `homerunpet.fill` service.

The service accepts:

- `portions`: Number of portions to dispense (1–3).
- `device_serial`: Optional when only one litter box is configured; required when multiple boxes are configured.

## Removal

1. Go to **Settings → Devices & services → HomerunPET** and delete the integration.
2. Remove **HomerunPET Basic** in the Marketplace, then restart Home Assistant.

## Disclaimer

This is an independent community project and is not affiliated with, endorsed by, or supported by HomerunPET.

Use at your own risk. Compatibility with devices other than the CS106 has not been verified.
