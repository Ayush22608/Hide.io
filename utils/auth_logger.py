"""
Authentication Logger - Secure logging of authentication attempts
Implements encrypted logging with rate limiting and account lockout protection
"""
import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from cryptography.fernet import Fernet
import base64
import hashlib


class AuthLogger:
    """Manages secure authentication logging with encryption and rate limiting."""
    
    LOG_DIR = Path.home() / ".hideio"
    LOG_FILE = LOG_DIR / "auth_log.enc"
    MAX_FAILED_ATTEMPTS = 5
    LOCKOUT_DURATION_MINUTES = 15
    LOG_RETENTION_DAYS = 90
    
    @classmethod
    def _ensure_log_dir(cls):
        """Ensure the log directory exists."""
        cls.LOG_DIR.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def _get_encryption_key(cls):
        """
        Generate a consistent encryption key for log files.
        Uses a device-specific key derived from the log directory path.
        """
        # Create a consistent key based on the log directory path
        key_material = str(cls.LOG_DIR).encode() + b"HIDEIO_LOG_ENCRYPTION"
        key_hash = hashlib.sha256(key_material).digest()
        return base64.urlsafe_b64encode(key_hash)
    
    @classmethod
    def _encrypt_data(cls, data):
        """Encrypt log data."""
        try:
            key = cls._get_encryption_key()
            fernet = Fernet(key)
            json_data = json.dumps(data)
            encrypted = fernet.encrypt(json_data.encode())
            return encrypted
        except Exception as e:
            print(f"Error encrypting log data: {e}")
            return None
    
    @classmethod
    def _decrypt_data(cls):
        """Decrypt and load log data."""
        if not cls.LOG_FILE.exists():
            return []
        
        try:
            key = cls._get_encryption_key()
            fernet = Fernet(key)
            
            with open(cls.LOG_FILE, 'rb') as f:
                encrypted_data = f.read()
            
            if not encrypted_data:
                return []
            
            decrypted = fernet.decrypt(encrypted_data)
            return json.loads(decrypted.decode())
        except Exception as e:
            print(f"Error decrypting log data: {e}")
            return []
    
    @classmethod
    def _save_logs(cls, logs):
        """Save encrypted logs to file."""
        cls._ensure_log_dir()
        encrypted = cls._encrypt_data(logs)
        if encrypted:
            try:
                with open(cls.LOG_FILE, 'wb') as f:
                    f.write(encrypted)
                return True
            except Exception as e:
                print(f"Error saving logs: {e}")
                return False
        return False
    
    @classmethod
    def _clean_old_logs(cls, logs):
        """Remove logs older than retention period."""
        cutoff_date = datetime.now() - timedelta(days=cls.LOG_RETENTION_DAYS)
        return [
            log for log in logs
            if datetime.fromisoformat(log['timestamp']) > cutoff_date
        ]
    
    @classmethod
    def log_attempt(cls, username, method, success, ip_address=None, details=None):
        """
        Log an authentication attempt.
        
        Args:
            username (str): Username attempting authentication (or "Unknown" for passphrase)
            method (str): Authentication method used ('pin', 'password', 'passphrase')
            success (bool): Whether the attempt was successful
            ip_address (str, optional): IP address of the attempt
            details (str, optional): Additional details about the attempt
        
        Returns:
            bool: True if logged successfully
        """
        logs = cls._decrypt_data()
        
        # Create log entry
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'username': username,
            'method': method,
            'success': success,
            'ip_address': ip_address or 'localhost',
            'details': details or ('Successful login' if success else 'Failed login attempt')
        }
        
        logs.append(log_entry)
        
        # Clean old logs
        logs = cls._clean_old_logs(logs)
        
        # Save logs
        return cls._save_logs(logs)
    
    @classmethod
    def get_logs(cls, limit=None, username=None, success_only=None):
        """
        Retrieve authentication logs.
        
        Args:
            limit (int, optional): Maximum number of logs to return
            username (str, optional): Filter by username
            success_only (bool, optional): Filter by success status
        
        Returns:
            list: List of log entries
        """
        logs = cls._decrypt_data()
        
        # Apply filters
        if username:
            logs = [log for log in logs if log.get('username') == username]
        
        if success_only is not None:
            logs = [log for log in logs if log.get('success') == success_only]
        
        # Sort by timestamp (most recent first)
        logs.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
        
        # Apply limit
        if limit:
            logs = logs[:limit]
        
        return logs
    
    @classmethod
    def get_failed_attempts_count(cls, username, since_minutes=15):
        """
        Get count of failed login attempts for a user within a time window.
        
        Args:
            username (str): Username to check
            since_minutes (int): Time window in minutes
        
        Returns:
            int: Number of failed attempts
        """
        logs = cls._decrypt_data()
        cutoff_time = datetime.now() - timedelta(minutes=since_minutes)
        
        failed_count = 0
        for log in logs:
            if (log.get('username') == username and 
                not log.get('success') and
                not log.get('cleared', False) and
                datetime.fromisoformat(log['timestamp']) > cutoff_time):
                failed_count += 1
        
        return failed_count
    
    @classmethod
    def is_account_locked(cls, username):
        """
        Check if an account is locked due to too many failed attempts.
        
        Args:
            username (str): Username to check
        
        Returns:
            tuple: (is_locked, minutes_remaining)
        """
        failed_count = cls.get_failed_attempts_count(username, cls.LOCKOUT_DURATION_MINUTES)
        
        if failed_count >= cls.MAX_FAILED_ATTEMPTS:
            # Find the most recent failed attempt
            logs = cls._decrypt_data()
            recent_failed = [
                log for log in logs
                if log.get('username') == username and not log.get('success') and not log.get('cleared', False)
            ]
            
            if recent_failed:
                recent_failed.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
                last_attempt_time = datetime.fromisoformat(recent_failed[0]['timestamp'])
                unlock_time = last_attempt_time + timedelta(minutes=cls.LOCKOUT_DURATION_MINUTES)
                
                if datetime.now() < unlock_time:
                    time_remaining = unlock_time - datetime.now()
                    minutes_remaining = int(time_remaining.total_seconds() / 60)
                    # Always show at least 1 minute if there's any time remaining
                    if minutes_remaining == 0 and time_remaining.total_seconds() > 0:
                        minutes_remaining = 1
                    return (True, minutes_remaining)
        
        return (False, 0)
    
    @classmethod
    def clear_failed_attempts(cls, username):
        """
        Clear failed login attempts for a user (called after successful login).
        Marks recent failed attempts as cleared so they don't count toward lockout.
        
        Args:
            username (str): Username to clear attempts for
        """
        logs = cls._decrypt_data()
        cutoff_time = datetime.now() - timedelta(minutes=cls.LOCKOUT_DURATION_MINUTES)
        
        # Mark recent failed attempts as cleared
        for log in logs:
            if (log.get('username') == username and 
                not log.get('success') and
                not log.get('cleared', False) and
                datetime.fromisoformat(log['timestamp']) > cutoff_time):
                log['cleared'] = True
                log['cleared_at'] = datetime.now().isoformat()
        
        cls._save_logs(logs)
    
    @classmethod
    def get_statistics(cls, username=None):
        """
        Get authentication statistics.
        
        Args:
            username (str, optional): Filter by username
        
        Returns:
            dict: Statistics including total attempts, success rate, etc.
        """
        logs = cls.get_logs(username=username)
        
        if not logs:
            return {
                'total_attempts': 0,
                'successful_attempts': 0,
                'failed_attempts': 0,
                'success_rate': 0.0,
                'last_login': None,
                'last_failed_attempt': None
            }
        
        total = len(logs)
        successful = len([log for log in logs if log.get('success')])
        failed = total - successful
        
        success_rate = (successful / total * 100) if total > 0 else 0.0
        
        # Find last successful login
        last_login = None
        for log in logs:
            if log.get('success'):
                last_login = log.get('timestamp')
                break
        
        # Find last failed attempt
        last_failed = None
        for log in logs:
            if not log.get('success'):
                last_failed = log.get('timestamp')
                break
        
        return {
            'total_attempts': total,
            'successful_attempts': successful,
            'failed_attempts': failed,
            'success_rate': success_rate,
            'last_login': last_login,
            'last_failed_attempt': last_failed
        }
    
    @classmethod
    def clear_all_logs(cls):
        """Clear all authentication logs (admin function)."""
        if cls.LOG_FILE.exists():
            try:
                cls.LOG_FILE.unlink()
                return True
            except Exception as e:
                print(f"Error clearing logs: {e}")
                return False
        return True
