"""
Battery Monitor Module
Reads battery level from system files and determines charging action.
"""

import os
from typing import Tuple

# Default battery path - may vary by system
BATTERY_PATH = "/sys/class/power_supply/BAT1/capacity"

# Charging thresholds
LOW_THRESHOLD = 10   # Turn ON plug below this
HIGH_THRESHOLD = 90  # Turn OFF plug at or above this


def get_battery_level() -> int:
    """
    Read current battery level from system.
    
    Returns:
        int: Battery percentage (0-100)
    
    Raises:
        FileNotFoundError: If battery path doesn't exist
        ValueError: If battery file contains invalid data
    """
    if not os.path.exists(BATTERY_PATH):
        raise FileNotFoundError(f"Battery path not found: {BATTERY_PATH}")
    
    with open(BATTERY_PATH, 'r') as f:
        level = int(f.read().strip())
    
    return level


def get_battery_status() -> str:
    """
    Get battery charging status (Charging, Discharging, Full, etc.)
    
    Returns:
        str: Battery status
    """
    status_path = BATTERY_PATH.replace('/capacity', '/status')
    
    try:
        with open(status_path, 'r') as f:
            return f.read().strip()
    except FileNotFoundError:
        return "Unknown"


def should_charge(battery_level: int, is_plug_on: bool) -> Tuple[str, str]:
    """
    Determine what action to take based on battery level and plug state.
    
    Args:
        battery_level: Current battery percentage
        is_plug_on: Current state of the smart plug
    
    Returns:
        Tuple of (action, message):
        - action: "on", "off", or "none"
        - message: Human-readable status message
    """
    if battery_level < LOW_THRESHOLD and not is_plug_on:
        return "on", f"🔌 CHARGING STARTED - Battery at {battery_level}%"
    
    elif battery_level >= HIGH_THRESHOLD and is_plug_on:
        return "off", f"✅ CHARGING COMPLETE - Battery at {battery_level}%"
    
    elif is_plug_on:
        return "none", f"⚡ Charging... ({battery_level}%)"
    
    else:
        return "none", f"💤 Waiting... ({battery_level}%)"


def get_charging_stats() -> dict:
    """
    Get detailed battery statistics.
    
    Returns:
        dict: Battery information including level, status, and energy data
    """
    stats = {
        'level': None,
        'status': None,
        'is_charging': None,
        'is_low': None,
        'is_full': None
    }
    
    try:
        stats['level'] = get_battery_level()
        stats['status'] = get_battery_status()
        stats['is_charging'] = stats['status'] == 'Charging'
        stats['is_low'] = stats['level'] < LOW_THRESHOLD
        stats['is_full'] = stats['level'] >= HIGH_THRESHOLD
    except (FileNotFoundError, ValueError) as e:
        print(f"Error reading battery: {e}")
    
    return stats
