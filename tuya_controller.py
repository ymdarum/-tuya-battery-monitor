"""
Tuya Controller Module
Handles communication with Tuya devices via Cloud API.
"""

import json
import os
from typing import Optional, List, Dict, Any

import tinytuya


class TuyaController:
    """Controller for Tuya smart devices via Cloud API."""
    
    def __init__(self, credentials_path: str = "tuya-credentials.json"):
        """
        Initialize Tuya controller with credentials.
        
        Args:
            credentials_path: Path to JSON file containing credentials
        """
        self.credentials_path = credentials_path
        self.creds = self._load_credentials()
        self.cloud = self._init_cloud()
        self.devices = self.creds.get('devices', [])
    
    def _load_credentials(self) -> dict:
        """Load credentials from JSON file."""
        # Check home directory first
        home_path = os.path.expanduser(f"~/.hermes/{self.credentials_path}")
        local_path = self.credentials_path
        
        if os.path.exists(home_path):
            path = home_path
        elif os.path.exists(local_path):
            path = local_path
        else:
            raise FileNotFoundError(
                f"Credentials file not found at {home_path} or {local_path}"
            )
        
        with open(path, 'r') as f:
            return json.load(f)
    
    def _init_cloud(self) -> tinytuya.Cloud:
        """Initialize Tuya Cloud connection."""
        api_cred = self.creds['api_credentials']
        return tinytuya.Cloud(
            apiRegion=api_cred['region'],
            apiKey=api_cred['apiKey'],
            apiSecret=api_cred['apiSecret']
        )
    
    def get_device_by_name(self, name: str) -> Optional[dict]:
        """
        Find a device by name (supports partial match).
        
        Args:
            name: Device name or partial name to search for
        
        Returns:
            Device dict if found, None otherwise
        """
        name_lower = name.lower()
        
        # Exact match first
        for device in self.devices:
            if device['name'].lower() == name_lower:
                return device
        
        # Partial match
        for device in self.devices:
            if name_lower in device['name'].lower():
                return device
        
        return None
    
    def get_device_status(self, device_id: str) -> Dict[str, Any]:
        """
        Get current status of a device.
        
        Args:
            device_id: Tuya device ID
        
        Returns:
            Status dict with DPS values
        """
        return self.cloud.getstatus(device_id)
    
    def is_plug_on(self, device_id: str) -> bool:
        """
        Check if a plug device is currently on.
        
        Args:
            device_id: Tuya device ID
        
        Returns:
            True if switch is on, False otherwise
        """
        status = self.get_device_status(device_id)
        dps = status.get('result', [])
        
        for item in dps:
            if item.get('code') == 'switch_1':
                return bool(item.get('value', False))
        
        return False
    
    def set_plug(self, device_id: str, state: bool) -> Dict[str, Any]:
        """
        Turn a plug on or off.
        
        Args:
            device_id: Tuya device ID
            state: True for on, False for off
        
        Returns:
            API response dict
        """
        return self.cloud.sendcommand(
            device_id,
            {"commands": [{"code": "switch_1", "value": state}]}
        )
    
    def turn_on(self, device_id: str) -> Dict[str, Any]:
        """Turn on a device."""
        return self.set_plug(device_id, True)
    
    def turn_off(self, device_id: str) -> Dict[str, Any]:
        """Turn off a device."""
        return self.set_plug(device_id, False)
    
    def get_all_status(self) -> List[Dict[str, Any]]:
        """
        Get status of all registered devices.
        
        Returns:
            List of device status dicts
        """
        results = []
        
        for device in self.devices:
            try:
                status = self.get_device_status(device['device_id'])
                is_on = self.is_plug_on(device['device_id'])
                results.append({
                    'name': device['name'],
                    'device_id': device['device_id'],
                    'type': device.get('type', 'Unknown'),
                    'is_on': is_on,
                    'status': status
                })
            except Exception as e:
                results.append({
                    'name': device['name'],
                    'device_id': device['device_id'],
                    'error': str(e)
                })
        
        return results
    
    def control_by_name(self, name: str, action: str) -> Dict[str, Any]:
        """
        Control a device by name.
        
        Args:
            name: Device name
            action: "on", "off", or "status"
        
        Returns:
            Result dict with action taken and response
        """
        device = self.get_device_by_name(name)
        
        if not device:
            return {'success': False, 'error': f"Device '{name}' not found"}
        
        device_id = device['device_id']
        
        if action == "status":
            status = self.get_device_status(device_id)
            is_on = self.is_plug_on(device_id)
            return {
                'success': True,
                'name': device['name'],
                'is_on': is_on,
                'status': status
            }
        
        elif action == "on":
            result = self.turn_on(device_id)
            return {
                'success': result.get('success', False),
                'name': device['name'],
                'action': 'on',
                'result': result
            }
        
        elif action == "off":
            result = self.turn_off(device_id)
            return {
                'success': result.get('success', False),
                'name': device['name'],
                'action': 'off',
                'result': result
            }
        
        else:
            return {'success': False, 'error': f"Unknown action: {action}"}


def create_controller(credentials_path: str = "tuya-credentials.json") -> TuyaController:
    """Factory function to create a TuyaController instance."""
    return TuyaController(credentials_path)
