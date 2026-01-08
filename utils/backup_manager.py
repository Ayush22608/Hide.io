"""
Backup Manager - Create and restore encrypted vault backups
"""
import json
import os
import zipfile
import hashlib
from pathlib import Path
from datetime import datetime
from cryptography.fernet import Fernet
import base64


class BackupManager:
    """Manages vault backup creation and restoration."""
    
    VAULT_DIR = Path.home() / ".hideio" / "vault"
    TEMP_BACKUP_DIR = Path.home() / ".hideio" / "temp_backup"
    CONFIG_FILE = Path.home() / ".hideio" / "user.json"
    VERIFICATION_FILE = Path.home() / ".hideio" / "verify.dat"
    METADATA_FILE = Path.home() / ".hideio" / "vault_metadata.json"
    
    @classmethod
    def _ensure_dirs(cls):
        """Ensure necessary directories exist."""
        cls.VAULT_DIR.mkdir(parents=True, exist_ok=True)
        cls.TEMP_BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def _get_encryption_key(cls, passphrase):
        """
        Generate encryption key from passphrase.
        
        Args:
            passphrase (str): User's passphrase
        
        Returns:
            bytes: Fernet encryption key
        """
        key_hash = hashlib.sha256(passphrase.encode()).digest()
        return base64.urlsafe_b64encode(key_hash)
    
    @classmethod
    def get_passphrase_hash(cls, passphrase):
        """
        Get SHA-256 hash of passphrase for backup key generation.
        
        Args:
            passphrase (str): User's passphrase
        
        Returns:
            str: Hexadecimal hash of passphrase
        """
        return hashlib.sha256(passphrase.encode()).hexdigest()
    
    @classmethod
    def create_backup(cls, passphrase, include_metadata=True):
        """
        Create an encrypted backup of the entire vault.
        
        Args:
            passphrase (str): User's passphrase for encryption
            include_metadata (bool): Include user config and verification file
        
        Returns:
            tuple: (success: bool, backup_data: bytes, metadata: dict)
        """
        cls._ensure_dirs()
        
        try:
            # Create temporary backup directory
            backup_temp = cls.TEMP_BACKUP_DIR / f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            backup_temp.mkdir(exist_ok=True)
            
            # Collect files to backup
            files_to_backup = []
            
            # Add vault files
            if cls.VAULT_DIR.exists():
                for file_path in cls.VAULT_DIR.rglob('*'):
                    if file_path.is_file():
                        files_to_backup.append(('vault', file_path))
            
            # Add metadata files if requested
            if include_metadata:
                if cls.CONFIG_FILE.exists():
                    files_to_backup.append(('config', cls.CONFIG_FILE))
                if cls.VERIFICATION_FILE.exists():
                    files_to_backup.append(('verification', cls.VERIFICATION_FILE))
            
            # Always add vault metadata file (critical for vault functionality)
            if cls.METADATA_FILE.exists():
                files_to_backup.append(('metadata', cls.METADATA_FILE))
            
            # Create backup manifest
            manifest = {
                'version': '1.0',
                'created_at': datetime.now().isoformat(),
                'file_count': len(files_to_backup),
                'includes_metadata': include_metadata,
                'passphrase_hash': cls.get_passphrase_hash(passphrase)
            }
            
            # Create ZIP archive
            zip_path = backup_temp / "backup.zip"
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                # Add manifest
                zipf.writestr('manifest.json', json.dumps(manifest, indent=2))
                
                # Add all files
                for file_type, file_path in files_to_backup:
                    # Calculate relative path
                    if file_type == 'vault':
                        arcname = f"vault/{file_path.relative_to(cls.VAULT_DIR)}"
                    else:
                        arcname = f"{file_type}/{file_path.name}"
                    
                    zipf.write(file_path, arcname)
            
            # Read the ZIP file
            with open(zip_path, 'rb') as f:
                zip_data = f.read()
            
            # Encrypt the ZIP file
            key = cls._get_encryption_key(passphrase)
            fernet = Fernet(key)
            encrypted_data = fernet.encrypt(zip_data)
            
            # Calculate backup size and hash
            backup_size = len(encrypted_data)
            backup_hash = hashlib.sha256(encrypted_data).hexdigest()
            
            # Cleanup temp files
            zip_path.unlink()
            backup_temp.rmdir()
            
            # Prepare metadata for remote storage
            backup_metadata = {
                'timestamp': datetime.now().isoformat(),
                'size': backup_size,
                'hash': backup_hash,
                'file_count': len(files_to_backup),
                'version': '1.0'
            }
            
            return (True, encrypted_data, backup_metadata)
            
        except Exception as e:
            print(f"Backup creation error: {e}")
            return (False, None, {'error': str(e)})
    
    @classmethod
    def restore_backup(cls, encrypted_data, passphrase, verify_hash=None):
        """
        Restore vault from encrypted backup data.
        
        Args:
            encrypted_data (bytes): Encrypted backup data
            passphrase (str): User's passphrase for decryption
            verify_hash (str, optional): Expected SHA-256 hash for verification
        
        Returns:
            tuple: (success: bool, message: str, restored_files: int)
        """
        try:
            # Verify hash if provided
            if verify_hash:
                actual_hash = hashlib.sha256(encrypted_data).hexdigest()
                if actual_hash != verify_hash:
                    return (False, "Backup data integrity check failed", 0)
            
            # Decrypt the data
            key = cls._get_encryption_key(passphrase)
            fernet = Fernet(key)
            
            try:
                zip_data = fernet.decrypt(encrypted_data)
            except Exception:
                return (False, "Invalid passphrase or corrupted backup", 0)
            
            # Create temporary file for ZIP
            cls._ensure_dirs()
            temp_zip = cls.TEMP_BACKUP_DIR / "restore_temp.zip"
            
            with open(temp_zip, 'wb') as f:
                f.write(zip_data)
            
            # Extract and verify manifest
            with zipfile.ZipFile(temp_zip, 'r') as zipf:
                # Read manifest
                manifest_data = zipf.read('manifest.json')
                manifest = json.loads(manifest_data)
                
                # Verify passphrase hash
                if manifest.get('passphrase_hash') != cls.get_passphrase_hash(passphrase):
                    temp_zip.unlink()
                    return (False, "Passphrase does not match backup", 0)
                
                # Extract all files
                restored_count = 0
                
                for file_info in zipf.namelist():
                    if file_info == 'manifest.json':
                        continue
                    
                    # Determine destination
                    if file_info.startswith('vault/'):
                        # Vault file
                        relative_path = file_info[6:]  # Remove 'vault/' prefix
                        dest_path = cls.VAULT_DIR / relative_path
                        dest_path.parent.mkdir(parents=True, exist_ok=True)
                        
                        with zipf.open(file_info) as source, open(dest_path, 'wb') as dest:
                            dest.write(source.read())
                        restored_count += 1
                    
                    elif file_info.startswith('config/'):
                        # Config file
                        if manifest.get('includes_metadata'):
                            dest_path = cls.CONFIG_FILE
                            with zipf.open(file_info) as source, open(dest_path, 'wb') as dest:
                                dest.write(source.read())
                            restored_count += 1
                    
                    elif file_info.startswith('verification/'):
                        # Verification file
                        if manifest.get('includes_metadata'):
                            dest_path = cls.VERIFICATION_FILE
                            with zipf.open(file_info) as source, open(dest_path, 'wb') as dest:
                                dest.write(source.read())
                            restored_count += 1
                    
                    elif file_info.startswith('metadata/'):
                        # Vault metadata file - merge with existing instead of replacing
                        # Load existing metadata
                        existing_metadata = {}
                        if cls.METADATA_FILE.exists():
                            try:
                                with open(cls.METADATA_FILE, 'r') as f:
                                    existing_metadata = json.load(f)
                            except:
                                existing_metadata = {}
                        
                        # Load backup metadata
                        backup_metadata = {}
                        with zipf.open(file_info) as source:
                            backup_metadata = json.loads(source.read())
                        
                        # Merge: backup metadata takes precedence, but keep existing entries not in backup
                        merged_metadata = existing_metadata.copy()
                        merged_metadata.update(backup_metadata)
                        
                        # Save merged metadata
                        with open(cls.METADATA_FILE, 'w') as f:
                            json.dump(merged_metadata, f, indent=2)
                        restored_count += 1
            
            # Cleanup
            temp_zip.unlink()
            
            return (True, f"Successfully restored {restored_count} files", restored_count)
            
        except Exception as e:
            print(f"Restore error: {e}")
            return (False, f"Restore failed: {str(e)}", 0)
    
    @classmethod
    def get_backup_info(cls, encrypted_data, passphrase):
        """
        Get information about a backup without restoring it.
        
        Args:
            encrypted_data (bytes): Encrypted backup data
            passphrase (str): User's passphrase for decryption
        
        Returns:
            dict: Backup information or None if invalid
        """
        try:
            # Decrypt the data
            key = cls._get_encryption_key(passphrase)
            fernet = Fernet(key)
            zip_data = fernet.decrypt(encrypted_data)
            
            # Create temporary file
            cls._ensure_dirs()
            temp_zip = cls.TEMP_BACKUP_DIR / "info_temp.zip"
            
            with open(temp_zip, 'wb') as f:
                f.write(zip_data)
            
            # Read manifest
            with zipfile.ZipFile(temp_zip, 'r') as zipf:
                manifest_data = zipf.read('manifest.json')
                manifest = json.loads(manifest_data)
            
            # Cleanup
            temp_zip.unlink()
            
            return manifest
            
        except Exception as e:
            print(f"Backup info error: {e}")
            return None
    
    @classmethod
    def estimate_backup_size(cls):
        """
        Estimate the size of a backup before creating it.
        
        Returns:
            int: Estimated size in bytes
        """
        total_size = 0
        
        # Calculate vault directory size
        if cls.VAULT_DIR.exists():
            for file_path in cls.VAULT_DIR.rglob('*'):
                if file_path.is_file():
                    total_size += file_path.stat().st_size
        
        # Add config files
        if cls.CONFIG_FILE.exists():
            total_size += cls.CONFIG_FILE.stat().st_size
        
        if cls.VERIFICATION_FILE.exists():
            total_size += cls.VERIFICATION_FILE.stat().st_size
        
        # Account for compression (estimate 50% compression ratio)
        # and encryption overhead (estimate 10% increase)
        estimated_size = int(total_size * 0.5 * 1.1)
        
        return estimated_size
