"""
File encryption and decryption utilities for Hide.io
"""
from cryptography.fernet import Fernet
import hashlib
import base64
import os
import json
from pathlib import Path
import shutil
from datetime import datetime


class FileEncryption:
    """Handle file and folder encryption/decryption operations."""
    
    VAULT_DIR = Path.home() / ".hideio" / "vault"
    METADATA_FILE = Path.home() / ".hideio" / "vault_metadata.json"
    
    # File type categories with emojis
    CATEGORIES = {
        "documents": {
            "extensions": [".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt", ".xls", ".xlsx", ".ppt", ".pptx"],
            "emoji": "📄",
            "color": "#4A90E2"
        },
        "images": {
            "extensions": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico"],
            "emoji": "🖼️",
            "color": "#E24A90"
        },
        "videos": {
            "extensions": [".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm", ".m4v"],
            "emoji": "🎬",
            "color": "#90E24A"
        },
        "audio": {
            "extensions": [".mp3", ".wav", ".ogg", ".flac", ".aac", ".wma", ".m4a"],
            "emoji": "🎵",
            "color": "#E2904A"
        },
        "archives": {
            "extensions": [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2"],
            "emoji": "📦",
            "color": "#9B59B6"
        },
        "other": {
            "extensions": [],
            "emoji": "📁",
            "color": "#95A5A6"
        }
    }
    
    def __init__(self, passphrase):
        """
        Initialize with user's passphrase.
        
        Args:
            passphrase (str): User's encryption passphrase
        """
        self.passphrase = passphrase
        self.key = self._passphrase_to_key(passphrase)
        self.fernet = Fernet(self.key)
        self._ensure_vault_dir()
    
    @staticmethod
    def _passphrase_to_key(passphrase):
        """Convert passphrase to Fernet key."""
        key_hash = hashlib.sha256(passphrase.encode()).digest()
        return base64.urlsafe_b64encode(key_hash)
    
    def _ensure_vault_dir(self):
        """Ensure vault directory exists."""
        self.VAULT_DIR.mkdir(parents=True, exist_ok=True)
        
        # Create category subdirectories
        for category in self.CATEGORIES:
            (self.VAULT_DIR / category).mkdir(exist_ok=True)
    
    def _load_metadata(self):
        """Load vault metadata (file mappings)."""
        if self.METADATA_FILE.exists():
            try:
                with open(self.METADATA_FILE, 'r') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_metadata(self, metadata):
        """Save vault metadata."""
        try:
            with open(self.METADATA_FILE, 'w') as f:
                json.dump(metadata, f, indent=2)
        except Exception as e:
            print(f"Error saving metadata: {e}")
    
    def _encrypt_filename(self, filename):
        """Encrypt a filename."""
        encrypted = self.fernet.encrypt(filename.encode())
        # Make it filesystem-safe
        return base64.urlsafe_b64encode(encrypted).decode()[:100]
    
    def _decrypt_filename(self, encrypted_filename):
        """Decrypt a filename."""
        try:
            encrypted = base64.urlsafe_b64decode(encrypted_filename.encode())
            return self.fernet.decrypt(encrypted).decode()
        except Exception:
            return "Unknown"
    
    def _get_category(self, filename):
        """Determine file category based on extension."""
        ext = Path(filename).suffix.lower()
        for category, info in self.CATEGORIES.items():
            if ext in info["extensions"]:
                return category
        return "other"
    
    def encrypt_file(self, file_path, callback=None):
        """
        Encrypt a file and store it in the vault.
        
        Args:
            file_path (str): Path to file to encrypt
            callback (function): Progress callback function
        
        Returns:
            tuple: (success, message, file_id)
        """
        try:
            file_path = Path(file_path)
            if not file_path.exists():
                return False, "File does not exist", None
            
            # Read original file
            with open(file_path, 'rb') as f:
                file_data = f.read()
            
            # Encrypt data
            encrypted_data = self.fernet.encrypt(file_data)
            
            # Generate unique file ID
            import uuid
            file_id = str(uuid.uuid4())
            
            # Get category
            category = self._get_category(file_path.name)
            
            # Encrypt filename
            encrypted_name = self._encrypt_filename(file_path.name)
            
            # Save encrypted file
            encrypted_path = self.VAULT_DIR / category / f"{file_id}.enc"
            with open(encrypted_path, 'wb') as f:
                f.write(encrypted_data)
            
            # Update metadata
            metadata = self._load_metadata()
            metadata[file_id] = {
                "encrypted_name": encrypted_name,
                "original_name": file_path.name,
                "category": category,
                "size": len(file_data),
                "encrypted_size": len(encrypted_data),
                "added_date": datetime.now().isoformat(),
                "encrypted_path": str(encrypted_path)
            }
            self._save_metadata(metadata)
            
            if callback:
                callback(100)
            
            return True, "File encrypted successfully", file_id
            
        except Exception as e:
            return False, f"Encryption failed: {str(e)}", None
    
    def encrypt_folder(self, folder_path, callback=None):
        """
        Encrypt all files in a folder recursively.
        
        Args:
            folder_path (str): Path to folder to encrypt
            callback (function): Progress callback function
        
        Returns:
            tuple: (success, message, file_ids)
        """
        try:
            folder_path = Path(folder_path)
            if not folder_path.exists():
                return False, "Folder does not exist", []
            
            file_ids = []
            files = list(folder_path.rglob('*'))
            files = [f for f in files if f.is_file()]
            
            total_files = len(files)
            if total_files == 0:
                return False, "No files found in folder", []
            
            for idx, file_path in enumerate(files):
                success, msg, file_id = self.encrypt_file(str(file_path))
                if success:
                    file_ids.append(file_id)
                
                if callback:
                    progress = int((idx + 1) / total_files * 100)
                    callback(progress)
            
            return True, f"Encrypted {len(file_ids)} files", file_ids
            
        except Exception as e:
            return False, f"Folder encryption failed: {str(e)}", []
    
    def decrypt_file(self, file_id, output_path=None):
        """
        Decrypt a file from the vault.
        
        Args:
            file_id (str): File ID to decrypt
            output_path (str): Where to save decrypted file (optional)
        
        Returns:
            tuple: (success, message, decrypted_path)
        """
        try:
            metadata = self._load_metadata()
            if file_id not in metadata:
                return False, "File not found in vault", None
            
            file_info = metadata[file_id]
            encrypted_path = Path(file_info["encrypted_path"])
            
            if not encrypted_path.exists():
                return False, "Encrypted file not found", None
            
            # Read encrypted file
            with open(encrypted_path, 'rb') as f:
                encrypted_data = f.read()
            
            # Decrypt data
            decrypted_data = self.fernet.decrypt(encrypted_data)
            
            # Determine output path
            if output_path is None:
                output_path = Path.home() / "Downloads" / file_info["original_name"]
            else:
                output_path = Path(output_path)
            
            # Ensure output directory exists
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Handle duplicate filenames
            if output_path.exists():
                base = output_path.stem
                ext = output_path.suffix
                counter = 1
                while output_path.exists():
                    output_path = output_path.parent / f"{base}_{counter}{ext}"
                    counter += 1
            
            # Save decrypted file
            with open(output_path, 'wb') as f:
                f.write(decrypted_data)
            
            return True, "File decrypted successfully", str(output_path)
            
        except Exception as e:
            return False, f"Decryption failed: {str(e)}", None
    
    def delete_file(self, file_id):
        """
        Delete a file from the vault.
        
        Args:
            file_id (str): File ID to delete
        
        Returns:
            tuple: (success, message)
        """
        try:
            metadata = self._load_metadata()
            if file_id not in metadata:
                return False, "File not found in vault"
            
            file_info = metadata[file_id]
            encrypted_path = Path(file_info["encrypted_path"])
            
            # Delete encrypted file
            if encrypted_path.exists():
                encrypted_path.unlink()
            
            # Remove from metadata
            del metadata[file_id]
            self._save_metadata(metadata)
            
            return True, "File deleted successfully"
            
        except Exception as e:
            return False, f"Deletion failed: {str(e)}"
    
    def get_all_files(self, category=None):
        """
        Get all files in vault, optionally filtered by category.
        
        Args:
            category (str): Category to filter by (optional)
        
        Returns:
            list: List of file info dictionaries
        """
        metadata = self._load_metadata()
        files = []
        
        for file_id, info in metadata.items():
            if category is None or info["category"] == category:
                file_entry = {
                    "id": file_id,
                    "name": info["original_name"],
                    "category": info["category"],
                    "size": info["size"],
                    "date": info["added_date"],
                    "emoji": self.CATEGORIES[info["category"]]["emoji"]
                }
                files.append(file_entry)
        
        # Sort by date (newest first)
        files.sort(key=lambda x: x["date"], reverse=True)
        return files
    
    def get_stats(self):
        """Get vault statistics."""
        metadata = self._load_metadata()
        
        stats = {
            "total_files": len(metadata),
            "total_size": 0,
            "categories": {}
        }
        
        for category in self.CATEGORIES:
            stats["categories"][category] = 0
        
        for file_info in metadata.values():
            stats["total_size"] += file_info["size"]
            category = file_info["category"]
            stats["categories"][category] += 1
        
        return stats
