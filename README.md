## homeassistant-homerunpet-basic
Vibe Coded Home Assistant HACS repo for HomeRunPet litter box.  Only includes binary sensor entities for Waste Bin, Refill Tank, Dome level, Waste Drawer, and Top Cover.  Also Buttons for Clean and Refill (1 portion only)

## Not yet submitted to Home Assistant Marketplace. 
- Early community release
- Tested with HomerunPET CS106
- Looking for testers with other HomerunPET models
- Contributions and pull requests welcome
- Looking for someone interested in becoming a co-maintainer

## Features

- Monitor litter supply status
- Monitor waste bin status
- Detect waste drawer removal
- Detect top cover removal or incorrect installation
- Start a cleaning cycle
- Add litter manually (1–3 portions)

## Supported Devices

- HomerunPET CS106

## Installation

### Manual installation

1. Copy the `custom_components/homerunpet` directory into your Home Assistant configuration's `custom_components` directory.
2. Restart Home Assistant.
3. Go to **Settings → Devices & Services**.
4. Select **Add Integration**.
5. Search for **HomerunPET** and follow the setup instructions.

## Configuration

The integration uses your HomerunPET account credentials to communicate with the HomerunPET cloud service.

A dedicated HomerunPET account shared with the device is supported.

## Entities

The integration provides:

| Entity | Type |
|---|---|
| Dome Litter | Binary sensor |
| Refill Tank | Binary sensor |
| Waste Bin | Binary sensor |
| Waste Drawer | Binary sensor |
| Top Cover | Binary sensor |
| Clean | Button |
| Fill | Button |

The binary sensors indicate problem conditions when active.

## Disclaimer

This is an independent community project and is not affiliated with or endorsed by HomerunPET.
