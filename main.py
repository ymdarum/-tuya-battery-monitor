#!/usr/bin/env python3
"""
Tuya Battery Monitor
Automatically controls a Tuya smart plug based on laptop battery level.

Battery Thresholds:
- Below 10%: Turn ON plug (start charging)
- 90% or above: Turn OFF plug (stop charging)

Usage:
    python3 main.py              # Run once
    python3 main.py --watch     # Run continuously
    python3 main.py --status     # Show current status only
"""

import argparse
import json
import os
import sys
import time
from datetime import datetime

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from battery_monitor import (
    get_battery_level,
    get_battery_status,
    should_charge,
    LOW_THRESHOLD,
    HIGH_THRESHOLD,
    BATTERY_PATH
)
from tuya_controller import TuyaController


def print_status(controller: TuyaController, battery_level: int, battery_status: str):
    """Print current status of everything."""
    print("=" * 50)
    print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🔋 Battery: {battery_level}% ({battery_status})")
    print("-" * 50)
    
    for device_status in controller.get_all_status():
        name = device_status['name']
        is_on = device_status.get('is_on', False)
        dev_type = device_status.get('type', 'Unknown')
        
        if 'error' in device_status:
            print(f"  ❌ {name} ({dev_type}): Error - {device_status['error']}")
        else:
            state = "🟢 ON" if is_on else "🔴 OFF"
            print(f"  {state} {name} ({dev_type})")
    
    print("=" * 50)


def monitor_and_control(controller: TuyaController, device_name: str = "SS2-Asus"):
    """
    Check battery and control plug accordingly.
    
    Args:
        controller: TuyaController instance
        device_name: Name of the plug device to control
    
    Returns:
        Tuple of (took_action: bool, message: str)
    """
    # Read battery
    try:
        battery_level = get_battery_level()
        battery_status = get_battery_status()
    except FileNotFoundError as e:
        return False, f"❌ Battery error: {e}"
    except ValueError as e:
        return False, f"❌ Battery data error: {e}"
    
    # Get current plug state
    device = controller.get_device_by_name(device_name)
    if not device:
        return False, f"❌ Device '{device_name}' not found"
    
    is_plug_on = controller.is_plug_on(device['device_id'])
    
    # Determine action
    action, message = should_charge(battery_level, is_plug_on)
    
    if action == "on":
        result = controller.turn_on(device['device_id'])
        if result.get('success'):
            return True, f"✅ {message}"
        else:
            return False, f"❌ Failed to turn on: {result}"
    
    elif action == "off":
        result = controller.turn_off(device['device_id'])
        if result.get('success'):
            return True, f"✅ {message}"
        else:
            return False, f"❌ Failed to turn off: {result}"
    
    else:
        return False, message  # No action taken


def run_once(verbose: bool = True):
    """Run monitoring check once."""
    try:
        controller = TuyaController()
    except FileNotFoundError as e:
        print(f"❌ {e}")
        print("   Make sure tuya-credentials.json exists in ~/.hermes/ or current directory")
        sys.exit(1)
    
    battery_level = get_battery_level()
    battery_status = get_battery_status()
    
    if verbose:
        print_status(controller, battery_level, battery_status)
    
    took_action, message = monitor_and_control(controller)
    print(message)
    
    return took_action


def run_watch(interval_seconds: int = 600):
    """
    Run monitoring in a continuous loop.
    
    Args:
        interval_seconds: Time between checks (default: 600 = 10 minutes)
    """
    print(f"🔄 Starting battery monitor (checks every {interval_seconds}s)")
    print(f"   Thresholds: <{LOW_THRESHOLD}% = ON, >={HIGH_THRESHOLD}% = OFF")
    print("   Press Ctrl+C to stop")
    print()
    
    while True:
        try:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            print(f"[{timestamp}] ", end="", flush=True)
            
            took_action = run_once(verbose=False)
            
            if not took_action:
                battery_level = get_battery_level()
                print(f"Battery {battery_level}% - no action needed")
            
            time.sleep(interval_seconds)
            
        except KeyboardInterrupt:
            print("\n\n👋 Stopping monitor. Goodbye!")
            sys.exit(0)


def show_status():
    """Show current status of all devices."""
    try:
        controller = TuyaController()
    except FileNotFoundError as e:
        print(f"❌ {e}")
        sys.exit(1)
    
    battery_level = get_battery_level()
    battery_status = get_battery_status()
    
    print_status(controller, battery_level, battery_status)


def main():
    parser = argparse.ArgumentParser(
        description="Tuya Battery Monitor - Smart charging control"
    )
    parser.add_argument(
        '--watch',
        action='store_true',
        help='Run continuously (every 10 minutes)'
    )
    parser.add_argument(
        '--interval',
        type=int,
        default=600,
        help='Check interval in seconds (default: 600)'
    )
    parser.add_argument(
        '--status',
        action='store_true',
        help='Show current status only'
    )
    parser.add_argument(
        '--device',
        type=str,
        default='SS2-Asus',
        help='Device name to control (default: SS2-Asus)'
    )
    parser.add_argument(
        '--on',
        action='store_true',
        help='Turn on the plug'
    )
    parser.add_argument(
        '--off',
        action='store_true',
        help='Turn off the plug'
    )
    
    args = parser.parse_args()
    
    # Handle direct commands
    if args.on or args.off:
        try:
            controller = TuyaController()
        except FileNotFoundError as e:
            print(f"❌ {e}")
            sys.exit(1)
        
        action = "on" if args.on else "off"
        result = controller.control_by_name(args.device, action)
        
        if result.get('success'):
            print(f"✅ {result['name']} turned {action}")
        else:
            print(f"❌ {result.get('error', 'Unknown error')}")
        sys.exit(0)
    
    # Show status
    if args.status:
        show_status()
        sys.exit(0)
    
    # Watch mode
    if args.watch:
        run_watch(args.interval)
    else:
        # Run once
        run_once()


if __name__ == "__main__":
    main()
