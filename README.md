# Tuya Battery Monitor

Automated battery monitoring system that controls a Tuya smart plug based on laptop battery level. When battery drops below 10%, the plug turns ON. When battery reaches 90%, the plug turns OFF.

## Features

- 🔋 **Smart Charging** - Automatically manages laptop charging
- ⏰ **Scheduled Monitoring** - Checks battery every 10 minutes
- ☁️ **Cloud Control** - Works via Tuya Cloud API (no local network required)
- 🔄 **Reliable** - Runs as a cron job with auto-restart

## Hardware Requirements

- Tuya-compatible smart plug (or smart socket)
- Laptop with accessible battery info via `/sys/class/power_supply/BAT1/`

## Software Requirements

- Python 3.11+
- Tuya IoT Cloud account (free)
- Internet connection (for cloud API)

## Setup

### 1. Clone and Install Dependencies

```bash
git clone <your-repo-url>
cd tuya-battery-monitor
pip install -r requirements.txt
```

### 2. Get Tuya Cloud Credentials

1. Create account at [iot.tuya.com](https://iot.tuya.com)
2. Create a Cloud Project (free tier)
3. Link your Tuya/Smart Life app account via QR code in the Devices tab
4. Enable API services: **IoT Core** and **Authorization**
5. Get your **Client ID** and **Client Secret** from the project overview

### 3. Get Your Device ID and Local Key

1. In your Tuya IoT project, go to **Cloud API Explorer**
2. Select **Device Management** → **Query Device Details**
3. Enter your device ID (from the Devices tab) and submit
4. Copy the **`local_key`** from the response

### 4. Configure Credentials

Create `tuya-credentials.json`:

```json
{
  "devices": [
    {
      "name": "Your-Device-Name",
      "device_id": "your-device-id-here",
      "local_key": "your-local-key-here",
      "ip": "device-ip-if-known",
      "type": "Smart plug",
      "model": "Your model name",
      "mac": "aa:bb:cc:dd:ee:ff"
    }
  ],
  "api_credentials": {
    "apiKey": "your-client-id",
    "apiSecret": "your-client-secret",
    "region": "your-region-code"
  }
}
```

**Region Codes:** `us` (America), `eu` (Europe), `cn` (China), `sg` (Singapore), `in` (India)

### 5. Run

```bash
python3 main.py
```

## Project Structure

```
tuya-battery-monitor/
├── README.md           # This file
├── requirements.txt    # Python dependencies
├── main.py             # Main monitoring script
├── battery_monitor.py  # Core monitoring logic
├── tuya_controller.py  # Tuya API wrapper
├── tuya-credentials.json.example  # Credentials template
└── .gitignore          # Git ignore rules
```

## How It Works

```
┌─────────────────────────────────────────────────────────────┐
│                    Battery Monitor                          │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │  Read BAT1   │───▶│   Compare    │───▶│ Control Plug │  │
│  │  Capacity    │    │   to 10%/90% │    │  via Tuya    │  │
│  └──────────────┘    └──────────────┘    └──────────────┘  │
│         │                   │                   │           │
│         ▼                   ▼                   ▼           │
│     7% < 10%           Action Needed         Turn ON        │
│     95% >= 90%          Action Needed         Turn OFF       │
└─────────────────────────────────────────────────────────────┘
```

### Charging Logic

| Battery Level | Plug State | Action |
|---------------|------------|--------|
| < 10% | OFF | Turn ON → Start charging |
| 10% - 89% | ON | Keep charging |
| 10% - 89% | OFF | Do nothing |
| ≥ 90% | ON | Turn OFF → Stop charging |
| ≥ 90% | OFF | Do nothing |

## Cron Job Setup (Optional)

For automatic background monitoring:

```bash
# Add to crontab -e
*/10 * * * * /usr/bin/python3 /path/to/main.py >> /var/log/battery-monitor.log 2>&1
```

## Troubleshooting

### "Cross-region access not allowed"

Your device is registered in a different region than your API. Check the region code in `tuya-credentials.json`. Common fixes:

- Singapore devices: use `"region": "sg"`
- US devices: use `"region": "us"`

### "No space permission"

Enable the required API permissions in your Tuya IoT project:
- Go to **API Services**
- Enable **IoT Core** and **Authorization**

### Battery path not found

The battery path may vary. Common paths:
- `/sys/class/power_supply/BAT0/capacity`
- `/sys/class/power_supply/BAT1/capacity`

Edit the `BATTERY_PATH` constant in `battery_monitor.py` if needed.

### Command times out

Tuya cloud commands can take a few seconds. The script has a 15-second timeout which should be sufficient for most cases.

## API Reference

This project uses the [TinyTuya](https://github.com/jasonacox/tinytuya) library for Tuya cloud API interaction.

## License

MIT License - feel free to use and modify.

## Author

Created with ❤️
