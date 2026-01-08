"""
Device Identifier - Generate unique device ID for backup quota management
"""
import hashlib
import platform
import uuid
from pathlib import Path


class DeviceID:
    """Generates and manages unique device identifiers."""
    
    DEVICE_ID_FILE = Path.home() / ".hideio" / "device_id.dat"
    
    @classmethod
    def _ensure_config_dir(cls):
        """Ensure the configuration directory exists."""
        cls.DEVICE_ID_FILE.parent.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def _generate_hardware_id(cls):
        """
        Generate a device ID based on hardware and system information.
        Uses multiple hardware identifiers for uniqueness.
        
        Returns:
            str: SHA-256 hash of combined hardware identifiers
        """
        identifiers = []
        
        # Get MAC address (most reliable)
        try:
            mac = ':'.join(['{:02x}'.format((uuid.getnode() >> elements) & 0xff)
                           for elements in range(0, 8*6, 8)][::-1])
            identifiers.append(mac)
        except:
            identifiers.append("no-mac")
        
        # Get system info
        identifiers.append(platform.node())  # Computer name
        identifiers.append(platform.machine())  # Machine type
        identifiers.append(platform.processor())  # Processor
        identifiers.append(platform.system())  # OS
        
        # Get Windows UUID (if on Windows)
        if platform.system() == "Windows":
            try:
                import subprocess
                result = subprocess.run(
                    ['wmic', 'csproduct', 'get', 'UUID'],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                uuid_line = result.stdout.strip().split('\n')
                if len(uuid_line) > 1:
                    identifiers.append(uuid_line[1].strip())
            except:
                pass
        
        # Combine all identifiers
        combined = "|".join(identifiers)
        
        # Hash the combined string
        device_id = hashlib.sha256(combined.encode()).hexdigest()
        
        return device_id
    
    @classmethod
    def get_device_id(cls):
        """
        Get the device ID. Creates one if it doesn't exist.
        
        Returns:
            str: 64-character hexadecimal device ID
        """
        cls._ensure_config_dir()
        
        # Check if device ID already exists
        if cls.DEVICE_ID_FILE.exists():
            try:
                with open(cls.DEVICE_ID_FILE, 'r') as f:
                    device_id = f.read().strip()
                    if device_id and len(device_id) == 64:
                        return device_id
            except:
                pass
        
        # Generate new device ID
        device_id = cls._generate_hardware_id()
        
        # Save it
        try:
            with open(cls.DEVICE_ID_FILE, 'w') as f:
                f.write(device_id)
        except:
            pass
        
        return device_id
    
    @classmethod
    def get_backup_key(cls, passphrase_hash):
        """
        Generate backup key from device ID and passphrase hash.
        This is used as the unique identifier for remote backups.
        
        Args:
            passphrase_hash (str): SHA-256 hash of the passphrase
        
        Returns:
            str: 64-character hexadecimal backup key
        """
        device_id = cls.get_device_id()
        
        # Combine device ID and passphrase hash
        combined = f"{device_id}:{passphrase_hash}"
        
        # Hash the combination
        backup_key = hashlib.sha256(combined.encode()).hexdigest()
        
        return backup_key
    
    @classmethod
    def verify_device(cls):
        """
        Verify that the current device matches the stored device ID.
        
        Returns:
            bool: True if device ID is consistent
        """
        if not cls.DEVICE_ID_FILE.exists():
            return True  # First run
        
        try:
            stored_id = cls.get_device_id()
            current_id = cls._generate_hardware_id()
            return stored_id == current_id
        except:
            return False
