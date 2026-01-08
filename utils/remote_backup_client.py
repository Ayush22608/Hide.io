"""
Remote Backup Client - Communicate with remote backup API
"""
import requests
import json
import os
from datetime import datetime
from typing import Optional, Dict, List, Tuple


class RemoteBackupClient:
    """Client for remote backup storage API."""
    
    def __init__(self, api_base_url: str, timeout: int = 5):
        """
        Initialize remote backup client.
        
        Args:
            api_base_url (str): Base URL of the backup API (e.g., "https://api.hideio-backup.com")
            timeout (int): Request timeout in seconds (default: 5)
        """
        self.api_base_url = api_base_url.rstrip('/')
        self.timeout = timeout
        
        # Get path to ca.crt in the root directory
        # Assuming this file is in src/utils/, go up two levels to reach root
        current_dir = os.path.dirname(os.path.abspath(__file__))
        root_dir = os.path.dirname(current_dir)
        self.ca_cert_path = os.path.join(root_dir, 'ca.crt')

        print(self.ca_cert_path)
        print(current_dir)
        print(os.listdir(root_dir))
        
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'User-Agent': 'HideIO-Client/1.0'
        })
        # Set certificate verification for the session
        self.session.verify = self.ca_cert_path
    
    def _make_request(self, method: str, endpoint: str, **kwargs) -> Tuple[bool, Dict]:
        """
        Make HTTP request to API.
        
        Args:
            method (str): HTTP method (GET, POST, PUT, DELETE)
            endpoint (str): API endpoint
            **kwargs: Additional arguments for requests
        
        Returns:
            tuple: (success: bool, response_data: dict)
        """
        url = f"{self.api_base_url}{endpoint}"
        
        try:
            response = self.session.request(
                method=method,
                url=url,
                timeout=self.timeout,
                **kwargs
            )
            
            # Parse response
            try:
                data = response.json()
            except:
                data = {'message': response.text}
            
            # Check status
            if response.status_code in [200, 201]:
                return (True, data)
            else:
                return (False, {
                    'error': data.get('error', 'Unknown error'),
                    'status_code': response.status_code,
                    'message': data.get('message', '')
                })
        
        except requests.exceptions.Timeout:
            return (False, {'error': 'Request timeout', 'message': 'Server did not respond in time'})
        except requests.exceptions.ConnectionError:
            return (False, {'error': 'Connection error', 'message': 'Could not connect to backup server'})
        except Exception as e:
            return (False, {'error': 'Request failed', 'message': str(e)})
    
    def check_quota(self, backup_key: str) -> Tuple[bool, Optional[Dict]]:
        """
        Check storage quota for a backup key.
        
        API Endpoint: GET /api/v1/quota/{backup_key}
        
        Args:
            backup_key (str): Unique backup key (hash of device_id + passphrase_hash)
        
        Returns:
            tuple: (success: bool, quota_info: dict or None)
            quota_info contains:
                - used_bytes: Current usage in bytes
                - total_bytes: Total quota in bytes
                - available_bytes: Remaining quota in bytes
                - backup_count: Number of backups stored
        """
        print(self.ca_cert_path)
        print(self.get_server_info())

        success, data = self._make_request('GET', f'/api/v1/quota/{backup_key}')
        return (success, data if success else None)
    
    def list_backups(self, backup_key: str) -> Tuple[bool, Optional[List[Dict]]]:
        """
        List all backups for a backup key.
        
        API Endpoint: GET /api/v1/backups/{backup_key}
        
        Args:
            backup_key (str): Unique backup key
        
        Returns:
            tuple: (success: bool, backups_list: list or None)
            Each backup in list contains:
                - backup_id: Unique backup identifier
                - timestamp: Creation timestamp
                - size: Backup size in bytes
                - hash: SHA-256 hash of backup data
                - metadata: Additional backup metadata
        """
        success, data = self._make_request('GET', f'/api/v1/backups/{backup_key}')
        
        if success:
            return (True, list(reversed(data.get('backups', []))))
        return (False, None)
    
    def upload_backup(self, backup_key: str, backup_data: bytes, 
                     metadata: Dict) -> Tuple[bool, Optional[Dict]]:
        """
        Upload a backup to remote storage.
        
        API Endpoint: POST /api/v1/backups/{backup_key}
        
        Args:
            backup_key (str): Unique backup key
            backup_data (bytes): Encrypted backup data
            metadata (dict): Backup metadata (timestamp, size, hash, etc.)
        
        Returns:
            tuple: (success: bool, response: dict or None)
            response contains:
                - backup_id: Assigned backup ID
                - message: Success message
                - quota: Updated quota information
        """
        # Prepare multipart upload
        files = {
            'backup': ('backup.enc', backup_data, 'application/octet-stream')
        }
        
        data = {
            'metadata': json.dumps(metadata)
        }
        
        try:
            url = f"{self.api_base_url}/api/v1/backups/{backup_key}"
            # Don't use session for file uploads - use direct request to avoid header conflicts
            response = requests.post(
                url=url,
                files=files,
                data=data,
                headers={'User-Agent': 'HideIO-Client/1.0'},
                timeout=self.timeout,
                verify=self.ca_cert_path
            )
            
            try:
                response_data = response.json()
            except:
                response_data = {'message': response.text}
            
            if response.status_code in [200, 201]:
                return (True, response_data)
            else:
                return (False, {
                    'error': response_data.get('error', 'Upload failed'),
                    'status_code': response.status_code,
                    'message': response_data.get('message', '')
                })
        
        except Exception as e:
            return (False, {'error': 'Upload failed', 'message': str(e)})
    
    def download_backup(self, backup_key: str, backup_id: str) -> Tuple[bool, Optional[bytes]]:
        """
        Download a backup from remote storage.
        
        API Endpoint: GET /api/v1/backups/{backup_key}/{backup_id}
        
        Args:
            backup_key (str): Unique backup key
            backup_id (str): Backup identifier
        
        Returns:
            tuple: (success: bool, backup_data: bytes or None)
        """
        try:
            url = f"{self.api_base_url}/api/v1/backups/{backup_key}/{backup_id}"
            response = requests.get(
                url=url,
                headers={'User-Agent': 'HideIO-Client/1.0'},
                timeout=self.timeout,
                verify=self.ca_cert_path
            )
            
            if response.status_code == 200:
                return (True, response.content)
            else:
                return (False, None)
        
        except Exception as e:
            print(f"Download error: {e}")
            return (False, None)
    
    def delete_backup(self, backup_key: str, backup_id: str) -> Tuple[bool, Optional[Dict]]:
        """
        Delete a backup from remote storage.
        
        API Endpoint: DELETE /api/v1/backups/{backup_key}/{backup_id}
        
        Args:
            backup_key (str): Unique backup key
            backup_id (str): Backup identifier
        
        Returns:
            tuple: (success: bool, response: dict or None)
        """
        success, data = self._make_request('DELETE', f'/api/v1/backups/{backup_key}/{backup_id}')
        return (success, data if success else None)
    
    def verify_backup(self, backup_key: str, backup_id: str, 
                     expected_hash: str) -> Tuple[bool, bool]:
        """
        Verify backup integrity without downloading.
        
        API Endpoint: POST /api/v1/backups/{backup_key}/{backup_id}/verify
        
        Args:
            backup_key (str): Unique backup key
            backup_id (str): Backup identifier
            expected_hash (str): Expected SHA-256 hash
        
        Returns:
            tuple: (success: bool, is_valid: bool)
        """
        payload = {'hash': expected_hash}
        success, data = self._make_request(
            'POST',
            f'/api/v1/backups/{backup_key}/{backup_id}/verify',
            json=payload
        )
        
        if success:
            return (True, data.get('valid', False))
        return (False, False)
    
    def get_server_info(self) -> Tuple[bool, Optional[Dict]]:
        """
        Get server information and status.
        
        API Endpoint: GET /api/v1/info
        
        Returns:
            tuple: (success: bool, info: dict or None)
            info contains:
                - version: API version
                - max_backup_size: Maximum backup size allowed
                - quota_per_device: Quota per device in bytes
                - status: Server status
        """
        success, data = self._make_request('GET', '/api/v1/info')
        return (success, data if success else None)


# Configuration
class BackupConfig:
    """Configuration for remote backup."""
    
    # Default API URL (can be changed by user)
    DEFAULT_API_URL = "https://192.168.2.234:8058"
    
    # Maximum backup size (50 MB)
    MAX_BACKUP_SIZE = 50 * 1024 * 1024  # 50 MB in bytes
    
    # Request timeout
    TIMEOUT = 60  # seconds
    
    @classmethod
    def get_api_url(cls) -> str:
        """
        Get configured API URL from settings or use default.
        
        Returns:
            str: API base URL
        """
        # Could read from config file in future
        return cls.DEFAULT_API_URL
    
    @classmethod
    def set_api_url(cls, url: str):
        """
        Set custom API URL.
        
        Args:
            url (str): Custom API URL
        """
        # Could save to config file in future
        cls.DEFAULT_API_URL = url
