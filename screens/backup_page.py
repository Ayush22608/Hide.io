"""
Backup page - Export and restore vault to/from remote storage
"""
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QFrame, QHBoxLayout,
    QScrollArea, QMessageBox, QLineEdit, QDialog, QDialogButtonBox,
    QProgressBar
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from utils.constants import (
    BACKGROUND_COLOR, TEXT_COLOR, BUTTON_COLOR, BUTTON_HOVER_COLOR,
    BORDER_COLOR, BUTTON_RADIUS
)
from utils.backup_manager import BackupManager
from utils.remote_backup_client import RemoteBackupClient, BackupConfig
from utils.device_id import DeviceID
from datetime import datetime
import requests


class BackupWorker(QThread):
    """Worker thread for backup operations."""
    progress = pyqtSignal(str)
    finished = pyqtSignal(bool, str)
    
    def __init__(self, operation, **kwargs):
        super().__init__()
        self.operation = operation
        self.kwargs = kwargs
    
    def run(self):
        try:
            if self.operation == 'upload':
                self._upload_backup()
            elif self.operation == 'download':
                self._download_backup()
        except requests.exceptions.ConnectionError as e:
            error_msg = f"Connection Error: Cannot reach server at {BackupConfig.get_api_url()}. Please check if server is running."
            print(f"[BackupWorker] {error_msg}")  # Debug logging
            self.finished.emit(False, error_msg)
        except requests.exceptions.Timeout as e:
            error_msg = "Timeout Error: Server took too long to respond. Try again later."
            print(f"[BackupWorker] {error_msg}")  # Debug logging
            self.finished.emit(False, error_msg)
        except Exception as e:
            error_msg = f"Error: {str(e)}"
            print(f"[BackupWorker] {error_msg}")  # Debug logging
            import traceback
            traceback.print_exc()
            self.finished.emit(False, error_msg)
    
    def _upload_backup(self):
        try:
            passphrase = self.kwargs['passphrase']
            
            self.progress.emit("Creating backup...")
            success, backup_data, metadata = BackupManager.create_backup(passphrase)
            
            if not success:
                error_msg = f"Backup creation failed: {metadata.get('error', 'Unknown error')}"
                print(f"[BackupWorker] {error_msg}")
                self.finished.emit(False, error_msg)
                return
        except Exception as e:
            error_msg = f"Error creating backup: {str(e)}"
            print(f"[BackupWorker] {error_msg}")
            import traceback
            traceback.print_exc()
            self.finished.emit(False, error_msg)
            return
        
        try:
            # Check size
            if len(backup_data) > BackupConfig.MAX_BACKUP_SIZE:
                size_mb = len(backup_data) / (1024 * 1024)
                self.finished.emit(False, f"Backup too large ({size_mb:.1f} MB). Maximum is 50 MB.")
                return
            
            self.progress.emit("Connecting to server...")
            # Use longer timeout for upload operations (60 seconds)
            api_url = BackupConfig.get_api_url()
            print(f"[BackupWorker] Connecting to {api_url}")
            client = RemoteBackupClient(api_url, timeout=60)
            
            # Get backup key
            passphrase_hash = BackupManager.get_passphrase_hash(passphrase)
            backup_key = DeviceID.get_backup_key(passphrase_hash)
            print(f"[BackupWorker] Backup key: {backup_key[:20]}...")
            
            # Check quota
            self.progress.emit("Checking quota...")
            quota_success, quota_info = client.check_quota(backup_key)
            print(f"[BackupWorker] Quota check: success={quota_success}, info={quota_info}")
            
            if not quota_success:
                self.finished.emit(False, f"Cannot connect to backup server at {api_url}. Server may be offline.")
                return
            
            if quota_success and quota_info:
                if quota_info['available_bytes'] < len(backup_data):
                    self.finished.emit(False, "Insufficient storage quota. Delete old backups first.")
                    return
            
            # Upload
            self.progress.emit("Uploading backup...")
            upload_success, response = client.upload_backup(backup_key, backup_data, metadata)
            print(f"[BackupWorker] Upload: success={upload_success}, response={response}")
            
            if upload_success:
                self.finished.emit(True, "Backup uploaded successfully!")
            else:
                if response:
                    error_msg = response.get('message', 'Upload failed')
                else:
                    error_msg = 'No response from server'
                self.finished.emit(False, error_msg)
        except requests.exceptions.ConnectionError as e:
            error_msg = f"Connection Error: Cannot reach server at {BackupConfig.get_api_url()}"
            print(f"[BackupWorker] {error_msg}: {str(e)}")
            self.finished.emit(False, error_msg)
        except requests.exceptions.Timeout as e:
            error_msg = "Timeout Error: Server took too long to respond"
            print(f"[BackupWorker] {error_msg}: {str(e)}")
            self.finished.emit(False, error_msg)
        except Exception as e:
            error_msg = f"Error during upload: {str(e)}"
            print(f"[BackupWorker] {error_msg}")
            import traceback
            traceback.print_exc()
            self.finished.emit(False, error_msg)
    
    def _download_backup(self):
        passphrase = self.kwargs['passphrase']
        backup_id = self.kwargs['backup_id']
        
        self.progress.emit("Connecting to server...")
        # Use longer timeout for download operations (60 seconds)
        client = RemoteBackupClient(BackupConfig.get_api_url(), timeout=60)
        
        # Get backup key
        passphrase_hash = BackupManager.get_passphrase_hash(passphrase)
        backup_key = DeviceID.get_backup_key(passphrase_hash)
        
        # Download
        self.progress.emit("Downloading backup...")
        download_success, backup_data = client.download_backup(backup_key, backup_id)
        
        if not download_success or not backup_data:
            self.finished.emit(False, "Download failed")
            return
        
        # Restore
        self.progress.emit("Restoring files...")
        restore_success, message, file_count = BackupManager.restore_backup(backup_data, passphrase)
        
        if restore_success:
            self.finished.emit(True, f"Restored {file_count} files successfully!")
        else:
            self.finished.emit(False, message)


class BackupPage(QWidget):
    """Backup and restore page with remote storage."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_screen = parent
        self.passphrase = None
        self.backup_worker = None
        self._create_ui()
    
    def set_passphrase(self, passphrase):
        """Set the passphrase for backup operations."""
        self.passphrase = passphrase
    
    def _create_ui(self):
        """Create backup UI."""
        # Prevent window resizing
        self.setMinimumHeight(600)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 35, 40, 35)
        layout.setSpacing(22)
        
        # Header block with premium styling (matching vault/settings pages)
        header_frame = QFrame()
        header_frame.setObjectName("BackupHeader")
        header_frame.setStyleSheet(f"""
            QFrame#BackupHeader {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                             stop:0 rgba(30, 30, 30, 0.95), stop:0.5 rgba(26, 26, 26, 0.9), stop:1 rgba(22, 22, 22, 0.95));
                border: 1px solid rgba(82, 255, 168, 0.25);
                border-radius: 18px;
            }}
        """)
        
        # Add subtle shadow effect
        try:
            from PyQt5.QtWidgets import QGraphicsDropShadowEffect
            from PyQt5.QtGui import QColor
            shadow = QGraphicsDropShadowEffect()
            shadow.setBlurRadius(25)
            shadow.setColor(QColor(0, 0, 0, 100))
            shadow.setOffset(0, 4)
            header_frame.setGraphicsEffect(shadow)
        except:
            pass
        
        header_inner = QHBoxLayout(header_frame)
        header_inner.setContentsMargins(28, 22, 28, 22)
        header_inner.setSpacing(16)
        
        # Left side: title and description
        title_layout = QVBoxLayout()
        title_layout.setSpacing(8)
        
        title = QLabel("💾 Remote Backup")
        title.setFont(QFont("Arial", 24, QFont.Bold))
        title.setStyleSheet(f"color: {BUTTON_COLOR}; letter-spacing: 0.8px; background: transparent;")
        title_layout.addWidget(title)
        
        desc = QLabel("Securely backup your vault to remote storage (50 MB quota)")
        desc.setFont(QFont("Arial", 12))
        desc.setStyleSheet(f"color: {TEXT_COLOR}; opacity: 0.75; background: transparent;")
        title_layout.addWidget(desc)
        
        header_inner.addLayout(title_layout)
        header_inner.addStretch()
        
        # Refresh button
        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.setFixedSize(120, 42)
        refresh_btn.setCursor(Qt.PointingHandCursor)
        refresh_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: #282828;
                color: {TEXT_COLOR};
                border-radius: 11px;
                border: 1px solid rgba(82, 255, 168, 0.25);
                padding: 8px 22px;
                font-weight: bold;
                font-size: 13px;
            }}
            QPushButton:hover {{
                background-color: #353535;
                border: 1px solid rgba(82, 255, 168, 0.4);
            }}
        """)
        refresh_btn.clicked.connect(self.refresh_backup_info)
        header_inner.addWidget(refresh_btn)
        
        layout.addWidget(header_frame)
        
        # Quota section
        self.quota_frame = self._create_quota_section()
        layout.addWidget(self.quota_frame)
        
        layout.addSpacing(10)
        
        # Backup section
        backup_frame = QFrame()
        backup_frame.setObjectName("backupFrame")
        backup_frame.setStyleSheet(f"""
            QFrame#backupFrame {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(28, 28, 28, 0.9), stop:1 rgba(21, 21, 21, 0.85));
                border: 1px solid rgba(82, 255, 168, 0.25);
                border-radius: 16px;
            }}
        """)
        
        # Add shadow effect
        try:
            from PyQt5.QtWidgets import QGraphicsDropShadowEffect
            from PyQt5.QtGui import QColor
            shadow = QGraphicsDropShadowEffect()
            shadow.setBlurRadius(20)
            shadow.setColor(QColor(0, 0, 0, 80))
            shadow.setOffset(0, 3)
            backup_frame.setGraphicsEffect(shadow)
        except:
            pass
        
        backup_layout = QVBoxLayout(backup_frame)
        backup_layout.setContentsMargins(28, 24, 28, 24)
        backup_layout.setSpacing(14)
        
        backup_title = QLabel("📦 Create New Backup")
        backup_title.setFont(QFont("Arial", 17, QFont.Bold))
        backup_title.setStyleSheet(f"color: {BUTTON_COLOR}; letter-spacing: 0.5px; background: transparent;")
        backup_layout.addWidget(backup_title)
        
        backup_desc = QLabel("Upload your vault to remote storage")
        backup_desc.setFont(QFont("Arial", 11))
        backup_desc.setStyleSheet(f"color: {TEXT_COLOR}; opacity: 0.7; background: transparent;")
        backup_layout.addWidget(backup_desc)
        
        backup_btn = QPushButton("Create and Upload Backup")
        backup_btn.setFixedHeight(44)
        backup_btn.setCursor(Qt.PointingHandCursor)
        backup_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 {BUTTON_COLOR}, stop:1 rgba(82, 255, 168, 0.85));
                color: #000000;
                border-radius: 11px;
                font-weight: bold;
                font-size: 13px;
                padding: 8px 22px;
                border: 1px solid rgba(255,255,255,0.15);
            }}
            QPushButton:hover {{
                background: {BUTTON_HOVER_COLOR};
            }}
        """)
        backup_btn.clicked.connect(self.create_backup)
        backup_layout.addWidget(backup_btn)
        
        layout.addWidget(backup_frame)
        
        # Stored backups section
        backups_title = QLabel("💾 Stored Backups")
        backups_title.setFont(QFont("Arial", 18, QFont.Bold))
        backups_title.setStyleSheet(f"color: {BUTTON_COLOR}; letter-spacing: 0.5px; padding-top: 8px; background: transparent;")
        layout.addWidget(backups_title)
        
        # Backups scroll area
        self.backups_scroll = QScrollArea()
        self.backups_scroll.setWidgetResizable(True)
        self.backups_scroll.setStyleSheet(f"""
            QScrollArea {{
                border: none;
                background-color: transparent;
            }}
            QScrollBar:vertical {{
                background: transparent;
                width: 12px;
                margin: 0px;
            }}
            QScrollBar::handle:vertical {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                           stop:0 rgba(82, 255, 168, 0.3), stop:1 rgba(82, 255, 168, 0.2));
                border-radius: 6px;
                min-height: 30px;
            }}
            QScrollBar::handle:vertical:hover {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                           stop:0 rgba(82, 255, 168, 0.5), stop:1 rgba(82, 255, 168, 0.4));
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
                background: rgba(255, 255, 255, 0.05);
                border-radius: 6px;
            }}
        """)
        
        self.backups_container = QWidget()
        self.backups_layout = QVBoxLayout(self.backups_container)
        self.backups_layout.setSpacing(14)
        self.backups_layout.setContentsMargins(0, 0, 0, 0)
        
        self.backups_scroll.setWidget(self.backups_container)
        layout.addWidget(self.backups_scroll)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFixedHeight(36)
        self.progress_bar.setStyleSheet(f"""
            QProgressBar {{
                border: 1px solid rgba(82, 255, 168, 0.3);
                border-radius: 12px;
                text-align: center;
                background-color: #1a1a1a;
                color: {TEXT_COLOR};
                font-weight: bold;
                font-size: 12px;
            }}
            QProgressBar::chunk {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                           stop:0 {BUTTON_COLOR}, stop:1 rgba(82, 255, 168, 0.85));
                border-radius: 10px;
            }}
        """)
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        # Message label
        self.message_label = QLabel("")
        self.message_label.setFont(QFont("Arial", 12, QFont.Bold))
        self.message_label.setStyleSheet(f"color: {BUTTON_COLOR}; font-weight: bold;")
        self.message_label.setAlignment(Qt.AlignCenter)
        self.message_label.setWordWrap(True)
        layout.addWidget(self.message_label)
        
        # Initial load
        self.refresh_backup_info()
    
    def _create_quota_section(self):
        """Create quota display section."""
        frame = QFrame()
        frame.setObjectName("quotaFrame")
        frame.setStyleSheet(f"""
            QFrame#quotaFrame {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(28, 28, 28, 0.9), stop:1 rgba(21, 21, 21, 0.85));
                border: 1px solid rgba(82, 255, 168, 0.25);
                border-radius: 16px;
            }}
        """)
        
        # Add shadow effect
        try:
            from PyQt5.QtWidgets import QGraphicsDropShadowEffect
            from PyQt5.QtGui import QColor
            shadow = QGraphicsDropShadowEffect()
            shadow.setBlurRadius(20)
            shadow.setColor(QColor(0, 0, 0, 80))
            shadow.setOffset(0, 3)
            frame.setGraphicsEffect(shadow)
        except:
            pass
        
        layout = QHBoxLayout(frame)
        layout.setSpacing(30)
        layout.setContentsMargins(28, 18, 28, 18)
        
        # Used storage
        used_widget = self._create_stat_widget("Used", "0.0 MB", "#FFD93D")
        self.used_label = used_widget
        self.used_value_label = used_widget.findChild(QLabel, "value_label")
        layout.addWidget(used_widget, 1)
        
        # Available storage
        available_widget = self._create_stat_widget("Available", "50.0 MB", "#51CF66")
        self.available_label = available_widget
        self.available_value_label = available_widget.findChild(QLabel, "value_label")
        layout.addWidget(available_widget, 1)
        
        # Backup count
        count_widget = self._create_stat_widget("Backups", "0", "#FFFFFF")
        self.count_label = count_widget
        self.count_value_label = count_widget.findChild(QLabel, "value_label")
        layout.addWidget(count_widget, 1)
        
        return frame
    
    def _create_stat_widget(self, label_text, value_text, color):
        """Create a single stat widget."""
        widget = QFrame()
        widget.setStyleSheet("background: transparent; border: none;")
        layout = QVBoxLayout(widget)
        layout.setSpacing(4)
        layout.setContentsMargins(0, 0, 0, 0)
        
        value_label = QLabel(value_text)
        value_label.setObjectName("value_label")
        value_label.setFont(QFont("Arial", 22, QFont.Bold))
        value_label.setStyleSheet(f"color: {color}; background: transparent;")
        value_label.setAlignment(Qt.AlignCenter)
        value_label.setWordWrap(False)
        layout.addWidget(value_label)
        
        label = QLabel(label_text)
        label.setFont(QFont("Arial", 12, QFont.Bold))
        label.setStyleSheet(f"color: {TEXT_COLOR}; opacity: 0.7; background: transparent;")
        label.setAlignment(Qt.AlignCenter)
        layout.addWidget(label)
        
        return widget
    
    def refresh_backup_info(self):
        """Refresh quota and backup list."""
        if not self.passphrase:
            self.message_label.setText("Passphrase not available. Please re-login.")
            self._update_stat(self.used_value_label, "0.0 MB")
            self._update_stat(self.available_value_label, "50.0 MB")
            self._update_stat(self.count_value_label, "0")
            self._display_no_backups()
            return
        
        self.message_label.setText("Connecting to backup server...")
        
        try:
            client = RemoteBackupClient(BackupConfig.get_api_url())
            passphrase_hash = BackupManager.get_passphrase_hash(self.passphrase)
            backup_key = DeviceID.get_backup_key(passphrase_hash)
            
            # Get quota
            quota_success, quota_info = client.check_quota(backup_key)
            if quota_success and quota_info:
                used_mb = quota_info['used_bytes'] / (1024 * 1024)
                available_mb = quota_info['available_bytes'] / (1024 * 1024)
                count = quota_info['backup_count']
                
                self._update_stat(self.used_value_label, f"{used_mb:.1f} MB")
                self._update_stat(self.available_value_label, f"{available_mb:.1f} MB")
                self._update_stat(self.count_value_label, str(count))
            else:
                self._update_stat(self.used_value_label, "N/A")
                self._update_stat(self.available_value_label, "N/A")
                self._update_stat(self.count_value_label, "N/A")
            
            # Get backups list
            list_success, backups = client.list_backups(backup_key)
            if list_success and type(backups) == list:
                if len(backups) == 0:
                    self._display_no_backups()
                else:
                    self._display_backups(backups)
                self.message_label.setText("")
            else:
                self._display_no_backups()
                self.message_label.setText("Server unavailable. Configure server URL in settings or install server.")
        
        except requests.exceptions.ConnectionError:
            self.message_label.setText("Cannot connect to backup server. Server may be offline or URL not configured.")
            self._update_stat(self.used_value_label, "N/A")
            self._update_stat(self.available_value_label, "N/A")
            self._update_stat(self.count_value_label, "N/A")
            self._display_no_backups()
        except requests.exceptions.Timeout:
            self.message_label.setText("Connection timeout. Server not responding.")
            self._update_stat(self.used_value_label, "N/A")
            self._update_stat(self.available_value_label, "N/A")
            self._update_stat(self.count_value_label, "N/A")
            self._display_no_backups()
        except Exception as e:
            self.message_label.setText(f"Error: {str(e)}")
            self._update_stat(self.used_value_label, "Error")
            self._update_stat(self.available_value_label, "Error")
            self._update_stat(self.count_value_label, "Error")
            self._display_no_backups()
    
    def _update_stat(self, value_label, value):
        """Update stat widget value."""
        value_label.setText(str(value))
    
    def _display_backups(self, backups):
        """Display list of backups."""
        # Clear existing
        while self.backups_layout.count():
            child = self.backups_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        # Add backup entries
        for backup in backups:
            entry = self._create_backup_entry(backup)
            self.backups_layout.addWidget(entry)
        
        self.backups_layout.addStretch()
    
    def _display_no_backups(self):
        """Display no backups message."""
        while self.backups_layout.count():
            child = self.backups_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        no_backups = QLabel("No backups available")
        no_backups.setFont(QFont("Arial", 14))
        no_backups.setStyleSheet(f"color: {TEXT_COLOR}; opacity: 0.5; background: transparent; padding: 40px;")
        no_backups.setAlignment(Qt.AlignCenter)
        self.backups_layout.addWidget(no_backups)
        self.backups_layout.addStretch()
    
    def _create_backup_entry(self, backup):
        """Create a backup entry widget."""
        frame = QFrame()
        frame.setObjectName("BackupEntry")
        frame.setStyleSheet(f"""
            QFrame#BackupEntry {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                           stop:0 #1a1a1a, stop:1 #181818);
                border: 1px solid rgba(82, 255, 168, 0.15);
                border-radius: 12px;
            }}
            QFrame#BackupEntry:hover {{
                border: 1px solid rgba(82, 255, 168, 0.3);
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                           stop:0 #1e1e1e, stop:1 #1c1c1c);
            }}
        """)
        
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)
        
        # Header
        header_layout = QHBoxLayout()
        
        # Timestamp
        timestamp = backup.get('timestamp', '')
        if timestamp:
            try:
                dt = datetime.fromisoformat(timestamp)
                system_time = dt.astimezone()
                time_str = system_time.strftime("%Y-%m-%d %H:%M:%S")
            except:
                time_str = timestamp
        else:
            time_str = "Unknown date"
        
        time_label = QLabel(f"📅 {time_str}")
        time_label.setFont(QFont("Arial", 13, QFont.Bold))
        time_label.setStyleSheet(f"color: {TEXT_COLOR};")
        header_layout.addWidget(time_label)
        
        header_layout.addStretch()
        
        # Size pill
        size_bytes = backup.get('size', 0)
        size_mb = size_bytes / (1024 * 1024)
        size_label = QLabel(f"{size_mb:.2f} MB")
        size_label.setFont(QFont("Arial", 11, QFont.Bold))
        size_label.setStyleSheet(f"""
            color: {BUTTON_COLOR};
            background-color: rgba(82, 255, 168, 0.12);
            padding: 4px 12px;
            border-radius: 8px;
        """)
        header_layout.addWidget(size_label)
        
        layout.addLayout(header_layout)
        
        # Metadata
        metadata = backup.get('metadata', {})
        if isinstance(metadata, str):
            import json
            try:
                metadata = json.loads(metadata)
            except:
                metadata = {}
        
        file_count = metadata.get('file_count', 'Unknown')
        info_label = QLabel(f"📄 Files: {file_count}")
        info_label.setFont(QFont("Arial", 11))
        info_label.setStyleSheet(f"""
            color: {TEXT_COLOR};
            opacity: 0.75;
            background-color: rgba(255,255,255,0.05);
            padding: 5px 12px;
            border-radius: 8px;
        """)
        layout.addWidget(info_label)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        # Restore button
        restore_btn = QPushButton("⬇ Restore")
        restore_btn.setFixedSize(110, 38)
        restore_btn.setCursor(Qt.PointingHandCursor)
        restore_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 {BUTTON_COLOR}, stop:1 rgba(82, 255, 168, 0.85));
                color: #000000;
                border-radius: 10px;
                font-weight: bold;
                font-size: 12px;
                border: 1px solid rgba(255,255,255,0.15);
            }}
            QPushButton:hover {{
                background: {BUTTON_HOVER_COLOR};
            }}
        """)
        restore_btn.clicked.connect(lambda: self.restore_backup(backup['backup_id']))
        button_layout.addWidget(restore_btn)
        
        # Delete button
        delete_btn = QPushButton("🗑 Delete")
        delete_btn.setFixedSize(100, 38)
        delete_btn.setCursor(Qt.PointingHandCursor)
        delete_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: #551f1f;
                color: {TEXT_COLOR};
                border-radius: 10px;
                font-weight: bold;
                font-size: 12px;
                border: 1px solid #6d2a2a;
            }}
            QPushButton:hover {{
                background-color: #7a2b2b;
            }}
        """)
        delete_btn.clicked.connect(lambda: self.delete_backup(backup['backup_id']))
        button_layout.addWidget(delete_btn)
        
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        return frame
    
    def create_backup(self):
        """Create and upload a new backup."""
        if not self.passphrase:
            self._show_result_dialog(
                "Error",
                "⚠️",
                "Passphrase Not Available",
                "Please re-login to continue.",
                is_error=True
            )
            return
        
        # Confirm with custom dialog
        from PyQt5.QtWidgets import QDialog
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Create Backup")
        dialog.setFixedWidth(500)
        dialog.setStyleSheet(f"""
            QDialog {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(18, 18, 18, 0.98), stop:1 rgba(12, 12, 12, 0.95));
                border: 2px solid rgba(82, 255, 168, 0.3);
                border-radius: 18px;
            }}
        """)
        
        layout = QVBoxLayout(dialog)
        layout.setSpacing(22)
        layout.setContentsMargins(32, 32, 32, 32)
        
        # Icon and title
        title_layout = QHBoxLayout()
        title_layout.setSpacing(14)
        
        icon_label = QLabel("💾")
        icon_label.setFont(QFont("Arial", 36))
        icon_label.setStyleSheet("background: transparent;")
        title_layout.addWidget(icon_label)
        
        title = QLabel("Create Backup")
        title.setFont(QFont("Arial", 20, QFont.Bold))
        title.setStyleSheet(f"color: {BUTTON_COLOR}; letter-spacing: 0.6px; background: transparent;")
        title_layout.addWidget(title)
        title_layout.addStretch()
        layout.addLayout(title_layout)
        
        layout.addSpacing(6)
        
        # Message with styled background
        msg = QLabel(
            "Create and upload a new backup to remote storage?\n\n"
            "📡 Note: The backup server must be running and configured."
        )
        msg.setFont(QFont("Arial", 12))
        msg.setStyleSheet(f"""
            color: {TEXT_COLOR};
            background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                       stop:0 rgba(82, 255, 168, 0.12), stop:1 rgba(82, 255, 168, 0.06));
            padding: 18px 20px;
            border-radius: 14px;
            border: 1px solid rgba(82, 255, 168, 0.2);
            line-height: 1.6;
        """)
        msg.setWordWrap(True)
        layout.addWidget(msg)
        
        layout.addSpacing(8)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        
        no_btn = QPushButton("Cancel")
        no_btn.setFixedHeight(48)
        no_btn.setFixedWidth(120)
        no_btn.setCursor(Qt.PointingHandCursor)
        no_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(51, 51, 51, 0.9), stop:1 rgba(40, 40, 40, 0.85));
                color: {TEXT_COLOR};
                border: 2px solid rgba(82, 255, 168, 0.2);
                border-radius: 12px;
                font-weight: bold;
                font-size: 13px;
                letter-spacing: 0.3px;
            }}
            QPushButton:hover {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(68, 68, 68, 0.95), stop:1 rgba(55, 55, 55, 0.9));
                border: 2px solid rgba(82, 255, 168, 0.4);
            }}
        """)
        no_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(no_btn)
        
        btn_layout.addStretch()
        
        yes_btn = QPushButton("✓ Create Backup")
        yes_btn.setFixedHeight(48)
        yes_btn.setFixedWidth(160)
        yes_btn.setCursor(Qt.PointingHandCursor)
        yes_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 {BUTTON_COLOR}, stop:1 rgba(82, 255, 168, 0.85));
                color: #000000;
                border-radius: 12px;
                font-weight: bold;
                font-size: 13px;
                border: 1px solid rgba(255,255,255,0.15);
                letter-spacing: 0.4px;
            }}
            QPushButton:hover {{
                background: {BUTTON_HOVER_COLOR};
            }}
        """)
        yes_btn.clicked.connect(dialog.accept)
        btn_layout.addWidget(yes_btn)
        
        layout.addLayout(btn_layout)
        
        reply = dialog.exec_()
        
        if reply != QDialog.Accepted:
            return
        
        # Start backup worker
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)  # Indeterminate
        self.message_label.setText("Creating backup...")
        
        self.backup_worker = BackupWorker('upload', passphrase=self.passphrase)
        self.backup_worker.progress.connect(self._on_progress)
        self.backup_worker.finished.connect(self._on_backup_finished)
        self.backup_worker.start()
    
    def restore_backup(self, backup_id):
        """Restore a backup."""
        if not self.passphrase:
            self._show_result_dialog(
                "Error",
                "⚠️",
                "Passphrase Not Available",
                "Please re-login to continue.",
                is_error=True
            )
            return
        
        # Confirm with custom dialog
        from PyQt5.QtWidgets import QDialog
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Restore Backup")
        dialog.setFixedWidth(520)
        dialog.setStyleSheet(f"""
            QDialog {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(18, 18, 18, 0.98), stop:1 rgba(12, 12, 12, 0.95));
                border: 2px solid rgba(255, 193, 7, 0.4);
                border-radius: 18px;
            }}
        """)
        
        layout = QVBoxLayout(dialog)
        layout.setSpacing(22)
        layout.setContentsMargins(32, 32, 32, 32)
        
        # Icon and title
        title_layout = QHBoxLayout()
        title_layout.setSpacing(14)
        
        icon_label = QLabel("⚠️")
        icon_label.setFont(QFont("Segoe UI Emoji", 36))
        icon_label.setStyleSheet("background: transparent;")
        title_layout.addWidget(icon_label)
        
        title = QLabel("Restore Backup")
        title.setFont(QFont("Arial", 20, QFont.Bold))
        title.setStyleSheet(f"color: #FFC107; letter-spacing: 0.6px; background: transparent;")
        title_layout.addWidget(title)
        title_layout.addStretch()
        layout.addLayout(title_layout)
        
        layout.addSpacing(6)
        
        # Warning message with styled background
        msg = QLabel(
            "This will replace all current vault files with the backup. Continue?\n\n"
            "⚠️ This action cannot be easily undone!\n"
            "📡 Note: The backup server must be running and configured."
        )
        msg.setFont(QFont("Arial", 12))
        msg.setStyleSheet(f"""
            color: {TEXT_COLOR};
            background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                       stop:0 rgba(255, 193, 7, 0.15), stop:1 rgba(255, 193, 7, 0.08));
            padding: 18px 20px;
            border-radius: 14px;
            border: 1px solid rgba(255, 193, 7, 0.3);
            line-height: 1.6;
        """)
        msg.setWordWrap(True)
        layout.addWidget(msg)
        
        layout.addSpacing(8)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        
        no_btn = QPushButton("Cancel")
        no_btn.setFixedHeight(48)
        no_btn.setFixedWidth(120)
        no_btn.setCursor(Qt.PointingHandCursor)
        no_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(51, 51, 51, 0.9), stop:1 rgba(40, 40, 40, 0.85));
                color: {TEXT_COLOR};
                border: 2px solid rgba(82, 255, 168, 0.2);
                border-radius: 12px;
                font-weight: bold;
                font-size: 13px;
                letter-spacing: 0.3px;
            }}
            QPushButton:hover {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(68, 68, 68, 0.95), stop:1 rgba(55, 55, 55, 0.9));
                border: 2px solid rgba(82, 255, 168, 0.4);
            }}
        """)
        no_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(no_btn)
        
        btn_layout.addStretch()
        
        yes_btn = QPushButton("⬇ Restore")
        yes_btn.setFixedHeight(48)
        yes_btn.setFixedWidth(140)
        yes_btn.setCursor(Qt.PointingHandCursor)
        yes_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 {BUTTON_COLOR}, stop:1 rgba(82, 255, 168, 0.85));
                color: #000000;
                border-radius: 12px;
                font-weight: bold;
                font-size: 13px;
                border: 1px solid rgba(255,255,255,0.15);
                letter-spacing: 0.4px;
            }}
            QPushButton:hover {{
                background: {BUTTON_HOVER_COLOR};
            }}
        """)
        yes_btn.clicked.connect(dialog.accept)
        btn_layout.addWidget(yes_btn)
        
        layout.addLayout(btn_layout)
        
        reply = dialog.exec_()
        
        if reply != QDialog.Accepted:
            return
        
        # Start restore worker
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)
        self.message_label.setText("Restoring backup...")
        
        self.backup_worker = BackupWorker('download', passphrase=self.passphrase, backup_id=backup_id)
        self.backup_worker.progress.connect(self._on_progress)
        self.backup_worker.finished.connect(self._on_restore_finished)
        self.backup_worker.start()
    
    def delete_backup(self, backup_id):
        """Delete a backup from remote storage."""
        if not self.passphrase:
            self._show_result_dialog(
                "Error",
                "⚠️",
                "Passphrase Not Available",
                "Please re-login to continue.",
                is_error=True
            )
            return
        
        # Confirm with custom dialog
        from PyQt5.QtWidgets import QDialog
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Delete Backup")
        dialog.setFixedWidth(500)
        dialog.setStyleSheet(f"""
            QDialog {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(18, 18, 18, 0.98), stop:1 rgba(12, 12, 12, 0.95));
                border: 2px solid rgba(255, 107, 107, 0.4);
                border-radius: 18px;
            }}
        """)
        
        layout = QVBoxLayout(dialog)
        layout.setSpacing(22)
        layout.setContentsMargins(32, 32, 32, 32)
        
        # Icon and title
        title_layout = QHBoxLayout()
        title_layout.setSpacing(14)
        
        icon_label = QLabel("⚠️")
        icon_label.setFont(QFont("Segoe UI Emoji", 36))
        icon_label.setStyleSheet("background: transparent;")
        title_layout.addWidget(icon_label)
        
        title = QLabel("Delete Backup")
        title.setFont(QFont("Arial", 20, QFont.Bold))
        title.setStyleSheet(f"color: #FF6B6B; letter-spacing: 0.6px; background: transparent;")
        title_layout.addWidget(title)
        title_layout.addStretch()
        layout.addLayout(title_layout)
        
        layout.addSpacing(6)
        
        # Warning message with styled background
        msg = QLabel(
            "Permanently delete this backup from remote storage?\n\n"
            "⚠️ This action cannot be undone!"
        )
        msg.setFont(QFont("Arial", 13))
        msg.setStyleSheet(f"""
            color: {TEXT_COLOR};
            background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                       stop:0 rgba(255, 107, 107, 0.15), stop:1 rgba(255, 107, 107, 0.08));
            padding: 18px 20px;
            border-radius: 14px;
            border: 1px solid rgba(255, 107, 107, 0.3);
            line-height: 1.6;
        """)
        msg.setWordWrap(True)
        layout.addWidget(msg)
        
        layout.addSpacing(8)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        
        no_btn = QPushButton("Cancel")
        no_btn.setFixedHeight(48)
        no_btn.setFixedWidth(120)
        no_btn.setCursor(Qt.PointingHandCursor)
        no_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(51, 51, 51, 0.9), stop:1 rgba(40, 40, 40, 0.85));
                color: {TEXT_COLOR};
                border: 2px solid rgba(82, 255, 168, 0.2);
                border-radius: 12px;
                font-weight: bold;
                font-size: 13px;
                letter-spacing: 0.3px;
            }}
            QPushButton:hover {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(68, 68, 68, 0.95), stop:1 rgba(55, 55, 55, 0.9));
                border: 2px solid rgba(82, 255, 168, 0.4);
            }}
        """)
        no_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(no_btn)
        
        btn_layout.addStretch()
        
        yes_btn = QPushButton("🗑️ Yes, Delete")
        yes_btn.setFixedHeight(48)
        yes_btn.setFixedWidth(160)
        yes_btn.setCursor(Qt.PointingHandCursor)
        yes_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(255, 107, 107, 0.9), stop:1 rgba(230, 80, 80, 0.85));
                color: #FFFFFF;
                border-radius: 12px;
                font-weight: bold;
                font-size: 13px;
                border: 1px solid rgba(255, 255, 255, 0.15);
                letter-spacing: 0.4px;
            }}
            QPushButton:hover {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(255, 130, 130, 0.95), stop:1 rgba(245, 100, 100, 0.9));
            }}
        """)
        yes_btn.clicked.connect(dialog.accept)
        btn_layout.addWidget(yes_btn)
        
        layout.addLayout(btn_layout)
        
        reply = dialog.exec_()
        
        if reply != QDialog.Accepted:
            return
        
        try:
            client = RemoteBackupClient(BackupConfig.get_api_url())
            passphrase_hash = BackupManager.get_passphrase_hash(self.passphrase)
            backup_key = DeviceID.get_backup_key(passphrase_hash)
            
            success, response = client.delete_backup(backup_key, backup_id)
            
            if success:
                self._show_result_dialog(
                    "Success",
                    "✅",
                    "Backup Deleted Successfully",
                    "The backup has been permanently removed from remote storage.",
                    is_error=False
                )
                self.refresh_backup_info()
            else:
                error_msg = response.get('message', 'Delete failed') if response else 'Delete failed'
                self._show_result_dialog(
                    "Delete Failed",
                    "⚠️",
                    "Could Not Delete Backup",
                    error_msg,
                    is_error=True
                )
        
        except requests.exceptions.ConnectionError:
            self._show_result_dialog(
                "Connection Error",
                "⚠️",
                "Cannot Connect to Backup Server",
                "Server may be offline.",
                is_error=True
            )
        except requests.exceptions.Timeout:
            self._show_result_dialog(
                "Timeout Error",
                "⚠️",
                "Connection Timeout",
                "Server not responding.",
                is_error=True
            )
        except Exception as e:
            self._show_result_dialog(
                "Error",
                "⚠️",
                "An Error Occurred",
                str(e),
                is_error=True
            )
    
    def _on_progress(self, message):
        """Handle progress updates."""
        self.progress_bar.setFormat(f"{message}")
        self.message_label.setText(message)
    
    def _on_backup_finished(self, success, message):
        """Handle backup completion."""
        self.progress_bar.setVisible(False)
        
        print(f"[BackupPage] Backup finished: success={success}, message={message}")
        
        # Ensure message is not empty
        if not message:
            message = "Unknown error occurred" if not success else "Operation completed"
        
        if success:
            self.message_label.setText("✅ " + message)
            self.refresh_backup_info()
            # Show success dialog using custom dialog
            self._show_result_dialog(
                "Backup Success",
                "✅",
                "Backup Uploaded Successfully",
                message,
                is_error=False
            )
        else:
            self.message_label.setText("❌ " + message)
            # Show error dialog using custom dialog
            self._show_result_dialog(
                "Backup Failed",
                "⚠️",
                "Failed to Upload Backup",
                message if message else "An unknown error occurred during backup.",
                is_error=True
            )
    
    def _on_restore_finished(self, success, message):
        """Handle restore completion."""
        self.progress_bar.setVisible(False)
        
        if success:
            self.message_label.setText("✅ " + message)
            
            # Refresh vault page to show restored files
            if hasattr(self.parent_screen, 'vault_page'):
                self.parent_screen.vault_page.refresh_display()
            
            # Show success dialog
            self._show_result_dialog(
                "Restore Success",
                "✅",
                "Backup Restored Successfully",
                message,
                is_error=False
            )
        else:
            self.message_label.setText("❌ " + message)
            # Show error dialog
            self._show_result_dialog(
                "Restore Failed",
                "⚠️",
                "Download/Restore Failed",
                message,
                is_error=True
            )
    
    def _show_result_dialog(self, title, icon, main_text, detail_text, is_error=False):
        """Show a result dialog with modern gradient styling."""
        from PyQt5.QtWidgets import QDialog
        
        # Create custom dialog with modern styling
        dialog = QDialog(self)
        dialog.setWindowTitle(title)
        dialog.setFixedWidth(550)
        
        # Set border color based on type
        border_color = "rgba(255, 107, 107, 0.4)" if is_error else "rgba(82, 255, 168, 0.3)"
        
        dialog.setStyleSheet(f"""
            QDialog {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(18, 18, 18, 0.98), stop:1 rgba(12, 12, 12, 0.95));
                border: 2px solid {border_color};
                border-radius: 18px;
            }}
        """)
        
        layout = QVBoxLayout(dialog)
        layout.setSpacing(22)
        layout.setContentsMargins(32, 32, 32, 32)
        
        # Icon and title layout
        title_layout = QHBoxLayout()
        title_layout.setSpacing(14)
        
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Arial", 36))
        icon_label.setStyleSheet("background: transparent;")
        icon_label.setFixedSize(50, 50)
        title_layout.addWidget(icon_label)
        
        title_label = QLabel(main_text)
        title_label.setFont(QFont("Arial", 19, QFont.Bold))
        title_label.setWordWrap(True)
        
        if is_error:
            title_color = "#FF6B6B"
        else:
            title_color = BUTTON_COLOR
        
        title_label.setStyleSheet(f"color: {title_color}; letter-spacing: 0.5px; background: transparent;")
        title_layout.addWidget(title_label, 1)
        layout.addLayout(title_layout)
        
        layout.addSpacing(6)
        
        # Detail message with styled background
        detail_label = QLabel(detail_text)
        detail_label.setFont(QFont("Arial", 12))
        
        if is_error:
            bg_gradient = """background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                       stop:0 rgba(255, 107, 107, 0.15), stop:1 rgba(255, 107, 107, 0.08));"""
            border = "border: 1px solid rgba(255, 107, 107, 0.3);"
        else:
            bg_gradient = """background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                       stop:0 rgba(82, 255, 168, 0.12), stop:1 rgba(82, 255, 168, 0.06));"""
            border = "border: 1px solid rgba(82, 255, 168, 0.2);"
        
        detail_label.setStyleSheet(f"""
            color: {TEXT_COLOR};
            {bg_gradient}
            padding: 18px 20px;
            border-radius: 14px;
            {border}
            line-height: 1.6;
        """)
        detail_label.setWordWrap(True)
        layout.addWidget(detail_label)
        
        layout.addSpacing(8)
        
        # OK button
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        ok_btn = QPushButton("✓ OK")
        ok_btn.setFixedHeight(48)
        ok_btn.setFixedWidth(130)
        ok_btn.setCursor(Qt.PointingHandCursor)
        
        if is_error:
            ok_btn.setStyleSheet(f"""
                QPushButton {{
                    background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                               stop:0 rgba(255, 107, 107, 0.9), stop:1 rgba(230, 80, 80, 0.85));
                    color: #FFFFFF;
                    border-radius: 12px;
                    font-weight: bold;
                    font-size: 13px;
                    border: 1px solid rgba(255, 255, 255, 0.15);
                    letter-spacing: 0.4px;
                }}
                QPushButton:hover {{
                    background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                               stop:0 rgba(255, 130, 130, 0.95), stop:1 rgba(245, 100, 100, 0.9));
                }}
            """)
        else:
            ok_btn.setStyleSheet(f"""
                QPushButton {{
                    background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                               stop:0 {BUTTON_COLOR}, stop:1 rgba(82, 255, 168, 0.85));
                    color: #000000;
                    border-radius: 12px;
                    font-weight: bold;
                    font-size: 13px;
                    border: 1px solid rgba(255,255,255,0.15);
                    letter-spacing: 0.4px;
                }}
                QPushButton:hover {{
                    background: {BUTTON_HOVER_COLOR};
                }}
            """)
        
        ok_btn.clicked.connect(dialog.accept)
        btn_layout.addWidget(ok_btn)
        
        layout.addLayout(btn_layout)
        
        # Show dialog modally
        dialog.exec_()
