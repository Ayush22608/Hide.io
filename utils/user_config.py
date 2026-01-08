import json
import os
import hashlib
import secrets
from pathlib import Path
from datetime import datetime
from cryptography.fernet import Fernet
import base64


class UserConfig:
    """Manages single-user configuration and data storage."""
    
    CONFIG_DIR = Path.home() / ".hideio"
    CONFIG_FILE = CONFIG_DIR / "user.json"
    VERIFICATION_FILE = CONFIG_DIR / "verify.dat"
    VERIFICATION_TEXT = "HIDEIO_VERIFICATION_SUCCESS"
    
    @classmethod
    def _ensure_config_dir(cls):
        """Ensure the configuration directory exists."""
        cls.CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def _load_user(cls):
        """Load user configuration from file."""
        cls._ensure_config_dir()
        if cls.CONFIG_FILE.exists():
            try:
                with open(cls.CONFIG_FILE, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return None
        return None
    
    @classmethod
    def _save_user(cls, user_data):
        """Save user configuration to file."""
        cls._ensure_config_dir()
        with open(cls.CONFIG_FILE, 'w') as f:
            json.dump(user_data, f, indent=4)
    
    @classmethod
    def user_exists(cls):
        """Check if a user has been registered on this device."""
        return cls._load_user() is not None
    
    @classmethod
    def generate_passphrase(cls):
        """
        Generate a random passphrase for file encryption.
        
        Returns:
            str: 32-character random passphrase
        """
        # Generate a 32-character random passphrase
        passphrase = secrets.token_urlsafe(32)
        return passphrase
    
    @classmethod
    def _passphrase_to_key(cls, passphrase):
        """
        Convert passphrase to a valid Fernet key.
        
        Args:
            passphrase (str): The passphrase
        
        Returns:
            bytes: Base64-encoded 32-byte key for Fernet
        """
        # Hash the passphrase to get consistent 32 bytes
        key_hash = hashlib.sha256(passphrase.encode()).digest()
        # Encode to base64 for Fernet
        return base64.urlsafe_b64encode(key_hash)
    
    @classmethod
    def _create_verification_file(cls, passphrase):
        """
        Create an encrypted verification file using the passphrase.
        
        Args:
            passphrase (str): The passphrase to use for encryption
        """
        try:
            key = cls._passphrase_to_key(passphrase)
            fernet = Fernet(key)
            encrypted_data = fernet.encrypt(cls.VERIFICATION_TEXT.encode())
            
            cls._ensure_config_dir()
            with open(cls.VERIFICATION_FILE, 'wb') as f:
                f.write(encrypted_data)
        except Exception as e:
            print(f"Error creating verification file: {e}")
            return False
        return True
    
    @classmethod
    def hash_credential(cls, credential):
        """
        Hash a credential (PIN or Password) using SHA256.
        
        Args:
            credential (str): The credential to hash
        
        Returns:
            str: Hashed credential
        """
        return hashlib.sha256(credential.encode()).hexdigest()
    
    @classmethod
    def _encrypt_passphrase(cls, passphrase, credential):
        """
        Encrypt passphrase using credential as key.
        
        Args:
            passphrase (str): The passphrase to encrypt
            credential (str): The credential to use as encryption key
        
        Returns:
            str: Base64-encoded encrypted passphrase
        """
        key = cls._passphrase_to_key(credential)
        fernet = Fernet(key)
        encrypted = fernet.encrypt(passphrase.encode())
        return base64.urlsafe_b64encode(encrypted).decode()
    
    @classmethod
    def _decrypt_passphrase(cls, encrypted_passphrase, credential):
        """
        Decrypt passphrase using credential as key.
        
        Args:
            encrypted_passphrase (str): The encrypted passphrase
            credential (str): The credential to use as decryption key
        
        Returns:
            str: Decrypted passphrase or None if failed
        """
        try:
            key = cls._passphrase_to_key(credential)
            fernet = Fernet(key)
            encrypted_bytes = base64.urlsafe_b64decode(encrypted_passphrase.encode())
            decrypted = fernet.decrypt(encrypted_bytes)
            return decrypted.decode()
        except Exception:
            return None
    
    @classmethod
    def create_user(cls, security_method="pin", credential=None):
        """
        Create a new user account (single user per device).
        
        Args:
            security_method (str): Security method ('pin' or 'password')
            credential (str): The credential (PIN or Password)
        
        Returns:
            dict: User data with passphrase if successful, None otherwise
        """
        if cls.user_exists():
            return None
        
        # Generate passphrase for file encryption
        passphrase = cls.generate_passphrase()
        
        # Create encrypted verification file
        if not cls._create_verification_file(passphrase):
            return None
        
        # Encrypt passphrase with credential
        encrypted_passphrase = cls._encrypt_passphrase(passphrase, credential)
        
        user_data = {
            "security_method": security_method,
            "credential_hash": cls.hash_credential(credential) if credential else None,
            "encrypted_passphrase": encrypted_passphrase,
            "created_at": datetime.now().isoformat()
        }
        
        cls._save_user(user_data)
        return {
            **user_data,
            "passphrase": passphrase  # Return passphrase to show to user once
        }
    
    @classmethod
    def verify_credential(cls, credential):
        """
        Verify user credential (PIN or Password) and return passphrase.
        
        Args:
            credential (str): The credential to verify
        
        Returns:
            tuple: (bool, str) - (is_valid, passphrase or None)
        """
        user = cls._load_user()
        if user is None:
            return (False, None)
        
        if user.get("security_method") == "biometric":
            return (False, None)  # Biometric verification handled separately
        
        credential_hash = cls.hash_credential(credential)
        if user.get("credential_hash") == credential_hash:
            # Credential is valid, decrypt passphrase
            encrypted_passphrase = user.get("encrypted_passphrase")
            if encrypted_passphrase:
                passphrase = cls._decrypt_passphrase(encrypted_passphrase, credential)
                return (True, passphrase)
            return (True, None)
        return (False, None)
    
    @classmethod
    def verify_passphrase(cls, passphrase):
        """
        Verify a passphrase by attempting to decrypt the verification file.
        
        Args:
            passphrase (str): The passphrase to verify
        
        Returns:
            bool: True if passphrase is correct, False otherwise
        """
        if not cls.VERIFICATION_FILE.exists():
            return False
        
        try:
            key = cls._passphrase_to_key(passphrase)
            fernet = Fernet(key)
            
            with open(cls.VERIFICATION_FILE, 'rb') as f:
                encrypted_data = f.read()
            
            decrypted_data = fernet.decrypt(encrypted_data).decode()
            return decrypted_data == cls.VERIFICATION_TEXT
        except Exception:
            return False
    
    @classmethod
    def get_security_method(cls):
        """Get the user's security method."""
        user = cls._load_user()
        return user.get("security_method") if user else None
    
    @classmethod
    def get_user_config(cls):
        """Get complete user configuration (without sensitive data)."""
        user = cls._load_user()
        if user is None:
            return None
        
        # Return config without credential hash
        return {
            "security_method": user.get("security_method"),
            "created_at": user.get("created_at")
        }
    
    @classmethod
    def get_username(cls):
        """
        Get the username (for single-user system, returns a consistent identifier).
        
        Returns:
            str: Username identifier
        """
        return "system_user"
    
    @classmethod
    def update_last_login(cls):
        """Update the last login timestamp."""
        user = cls._load_user()
        if user:
            user['last_login'] = datetime.now().isoformat()
            cls._save_user(user)
            return True
        return False
    
    @classmethod
    def get_last_login(cls):
        """Get the last login timestamp."""
        user = cls._load_user()
        if user:
            return user.get('last_login')
        return None
    
    @classmethod
    def reset_user(cls):
        """
        Reset/delete user account (full device reset).
        WARNING: This will delete all user data including encrypted files and verification file.
        
        Returns:
            bool: True if reset successfully
        """
        from utils.auth_logger import AuthLogger
        import shutil
        
        success = True
        
        # Log the account reset
        try:
            AuthLogger.log_attempt(
                cls.get_username(), 
                "system", 
                True, 
                details="Account reset/deleted by user"
            )
        except:
            pass  # Don't fail reset if logging fails
        
        # Clear all authentication logs
        try:
            AuthLogger.clear_all_logs()
        except Exception:
            success = False
        
        # Delete user configuration file
        if cls.CONFIG_FILE.exists():
            try:
                cls.CONFIG_FILE.unlink()
            except Exception:
                success = False
        
        # Delete verification file
        if cls.VERIFICATION_FILE.exists():
            try:
                cls.VERIFICATION_FILE.unlink()
            except Exception:
                success = False
        
        # Delete encrypted vault files
        vault_dir = Path.home() / ".hideio" / "vault"
        if vault_dir.exists():
            try:
                shutil.rmtree(vault_dir)
            except Exception:
                success = False
        
        # Delete vault metadata file
        metadata_file = Path.home() / ".hideio" / "vault_metadata.json"
        if metadata_file.exists():
            try:
                metadata_file.unlink()
            except Exception:
                success = False
        
        return success
