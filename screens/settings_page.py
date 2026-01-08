"""
Settings page - User settings and vault configuration
"""
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame,
    QScrollArea, QMessageBox, QFileDialog
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from utils.constants import (
    BACKGROUND_COLOR, TEXT_COLOR, BUTTON_COLOR, BUTTON_HOVER_COLOR,
    BORDER_COLOR, BUTTON_RADIUS
)
from utils.user_config import UserConfig
from utils.file_encryption import FileEncryption
from pathlib import Path
import shutil


class SettingsPage(QWidget):
    """Settings and configuration page."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_screen = parent
        self._create_ui()
    
    def _create_ui(self):
        """Create settings UI with scrolling."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 35, 40, 35)
        layout.setSpacing(22)
        
        # Header block with premium styling (matching vault page)
        header_frame = QFrame()
        header_frame.setObjectName("SettingsHeader")
        header_frame.setStyleSheet(f"""
            QFrame#SettingsHeader {{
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
        header_inner = QVBoxLayout(header_frame)
        header_inner.setContentsMargins(28, 22, 28, 22)
        header_inner.setSpacing(8)
        
        # Title with gradient color
        title = QLabel("⚙️ Settings")
        title.setFont(QFont("Arial", 24, QFont.Bold))
        title.setStyleSheet(f"color: {BUTTON_COLOR}; letter-spacing: 0.8px; background: transparent;")
        header_inner.addWidget(title)
        
        # Subtitle
        desc = QLabel("Manage your account and vault settings")
        desc.setFont(QFont("Arial", 12))
        desc.setStyleSheet(f"color: {TEXT_COLOR}; opacity: 0.75; background: transparent;")
        header_inner.addWidget(desc)
        
        layout.addWidget(header_frame)
        
        # Scroll area for content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet(f"""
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
        
        # Content widget
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 24, 0, 30)
        content_layout.setSpacing(26)
        
        # User info display
        self.user_info_frame = self._create_user_info_section()
        content_layout.addWidget(self.user_info_frame)
        
        # Account section
        account_frame = self._create_section(
            "👤 Account Settings",
            [
                ("Change Security Type", "Switch between PIN and Password", "🔄", self.change_security_type),
                ("Update Credential", "Change your current PIN or Password", "🔑", self.change_credentials),
            ]
        )
        content_layout.addWidget(account_frame)
        
        # Vault section
        vault_frame = self._create_section(
            "🗄️ Vault Management",
            [
                ("Clear All Files", "Delete all encrypted files from vault", "🗑️", self.clear_vault),
            ]
        )
        content_layout.addWidget(vault_frame)
        
        # About section
        about_frame = self._create_section(
            "ℹ️ About",
            [
                ("About Hideio", "View app information and features", "📱", self.show_about),
            ]
        )
        content_layout.addWidget(about_frame)
        
        # Message label
        self.message_label = QLabel("")
        self.message_label.setStyleSheet("color: #FFB84D; font-weight: bold;")
        self.message_label.setAlignment(Qt.AlignCenter)
        self.message_label.setWordWrap(True)
        content_layout.addWidget(self.message_label)
        
        content_layout.addStretch()
        
        scroll.setWidget(content)
        layout.addWidget(scroll)
    
    def _create_user_info_section(self):
        """Create user information display section."""
        frame = QFrame()
        frame.setObjectName("AccountOverview")
        frame.setStyleSheet(f"""
            QFrame#AccountOverview {{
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
        
        frame_layout = QVBoxLayout(frame)
        frame_layout.setContentsMargins(28, 24, 28, 24)
        frame_layout.setSpacing(16)
        
        section_title = QLabel("📊 Account Overview")
        section_title.setFont(QFont("Arial", 18, QFont.Bold))
        section_title.setStyleSheet(f"""
            color: {BUTTON_COLOR};
            letter-spacing: 0.8px;
            padding-bottom: 6px;
            background: transparent;
        """)
        frame_layout.addWidget(section_title)
        
        # User info labels with pill backgrounds
        self.security_method_label = QLabel("Security Method: Loading...")
        self.security_method_label.setFont(QFont("Arial", 13, QFont.Bold))
        self.security_method_label.setStyleSheet(f"""
            color: {TEXT_COLOR};
            background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                       stop:0 rgba(82, 255, 168, 0.12), stop:1 rgba(82, 255, 168, 0.06));
            padding: 14px 20px;
            border-radius: 14px;
            border: 1px solid rgba(82, 255, 168, 0.2);
        """)
        self.security_method_label.setWordWrap(True)
        frame_layout.addWidget(self.security_method_label)
        
        self.created_at_label = QLabel("Account Created: Loading...")
        self.created_at_label.setFont(QFont("Arial", 13, QFont.Bold))
        self.created_at_label.setStyleSheet(f"""
            color: {TEXT_COLOR};
            background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                       stop:0 rgba(82, 255, 168, 0.12), stop:1 rgba(82, 255, 168, 0.06));
            padding: 14px 20px;
            border-radius: 14px;
            border: 1px solid rgba(82, 255, 168, 0.2);
        """)
        self.created_at_label.setWordWrap(True)
        frame_layout.addWidget(self.created_at_label)
        
        return frame
    
    def refresh_user_info(self):
        """Refresh user information display."""
        user_config = UserConfig.get_user_config()
        if user_config:
            security_method = user_config.get("security_method", "unknown").upper()
            created_at = user_config.get("created_at", "Unknown")
            
            self.security_method_label.setText(f"Security Method: {security_method}")
            self.created_at_label.setText(f"Account Created: {created_at[:10]}")
    
    def _create_section(self, title, items):
        """Create settings section with items."""
        frame = QFrame()
        frame.setObjectName("SettingsSection")
        frame.setStyleSheet(f"""
            QFrame#SettingsSection {{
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
        
        frame_layout = QVBoxLayout(frame)
        frame_layout.setContentsMargins(28, 24, 28, 24)
        frame_layout.setSpacing(14)
        
        section_title = QLabel(title)
        section_title.setFont(QFont("Arial", 18, QFont.Bold))
        section_title.setStyleSheet(f"""
            color: {BUTTON_COLOR};
            letter-spacing: 0.8px;
            padding-bottom: 8px;
            background: transparent;
        """)
        frame_layout.addWidget(section_title)
        
        for item_title, item_desc, icon, callback in items:
            item_widget = self._create_setting_item(item_title, item_desc, icon, callback)
            frame_layout.addWidget(item_widget)
        
        return frame
    
    def _create_setting_item(self, title, description, icon, callback):
        """Create individual setting item."""
        item = QFrame()
        item.setObjectName("SettingItem")
        item.setCursor(Qt.PointingHandCursor)
        
        # Make the entire frame clickable
        item.mousePressEvent = lambda event: callback()
        
        item.setStyleSheet(f"""
            QFrame#SettingItem {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                           stop:0 rgba(26, 26, 26, 0.7), stop:1 rgba(24, 24, 24, 0.65));
                border: 1px solid rgba(82, 255, 168, 0.15);
                border-radius: 16px;
            }}
            QFrame#SettingItem:hover {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                           stop:0 rgba(34, 34, 34, 0.95), stop:1 rgba(30, 30, 30, 0.9));
                border: 1px solid rgba(82, 255, 168, 0.4);
            }}
        """)
        
        # Add floating shadow effect
        try:
            from PyQt5.QtWidgets import QGraphicsDropShadowEffect
            from PyQt5.QtGui import QColor
            shadow = QGraphicsDropShadowEffect()
            shadow.setBlurRadius(15)
            shadow.setColor(QColor(0, 0, 0, 60))
            shadow.setOffset(0, 2)
            item.setGraphicsEffect(shadow)
        except:
            pass
        
        item_layout = QHBoxLayout(item)
        item_layout.setContentsMargins(20, 18, 20, 18)
        item_layout.setSpacing(18)
        
        # Icon with gradient background and glow
        icon_frame = QFrame()
        icon_frame.setFixedSize(64, 64)
        icon_frame.setStyleSheet("""
            background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:1,
                       stop:0 rgba(82, 255, 168, 0.15), stop:1 rgba(82, 255, 168, 0.08));
            border-radius: 16px;
            border: 1px solid rgba(82, 255, 168, 0.25);
        """)
        icon_frame_layout = QVBoxLayout(icon_frame)
        icon_frame_layout.setContentsMargins(0, 0, 0, 0)
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Segoe UI Emoji", 30))
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet("background: transparent;")
        icon_frame_layout.addWidget(icon_label)
        item_layout.addWidget(icon_frame)
        
        # Text layout
        text_layout = QVBoxLayout()
        text_layout.setSpacing(8)
        
        title_label = QLabel(title)
        title_label.setFont(QFont("Arial", 14, QFont.Bold))
        title_label.setStyleSheet(f"""
            color: {TEXT_COLOR};
            letter-spacing: 0.3px;
            background: transparent;
        """)
        title_label.setWordWrap(True)
        text_layout.addWidget(title_label)
        
        desc_label = QLabel(description)
        desc_label.setFont(QFont("Arial", 11))
        desc_label.setStyleSheet(f"""
            color: {TEXT_COLOR};
            opacity: 0.7;
            letter-spacing: 0.2px;
            background: transparent;
        """)
        desc_label.setWordWrap(True)
        text_layout.addWidget(desc_label)
        
        item_layout.addLayout(text_layout, 1)
        
        # Arrow button with circular gradient background
        action_btn = QPushButton("›")
        action_btn.setFixedSize(48, 48)
        action_btn.setCursor(Qt.PointingHandCursor)
        action_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:1,
                           stop:0 rgba(82, 255, 168, 0.15), stop:1 rgba(82, 255, 168, 0.1));
                color: {BUTTON_COLOR};
                border: 1px solid rgba(82, 255, 168, 0.3);
                border-radius: 24px;
                font-size: 28px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:1,
                           stop:0 rgba(82, 255, 168, 0.25), stop:1 rgba(82, 255, 168, 0.18));
                border: 1px solid rgba(82, 255, 168, 0.5);
            }}
        """)
        action_btn.clicked.connect(callback)
        item_layout.addWidget(action_btn)
        
        return item
    
    def change_security_type(self):
        """Change between PIN and Password."""
        from PyQt5.QtWidgets import QDialog, QLineEdit, QRadioButton, QButtonGroup
        
        user_config = UserConfig.get_user_config()
        if not user_config:
            self.show_message("✗ Unable to load user configuration", "error")
            return
        
        current_method = user_config.get("security_method", "pin")
        
        # Create dialog with modern styling
        dialog = QDialog(self)
        dialog.setWindowTitle("Change Security Type")
        dialog.setFixedWidth(550)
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
        
        # Header with icon
        header_layout = QHBoxLayout()
        header_layout.setSpacing(12)
        
        icon_label = QLabel("🔄")
        icon_label.setFont(QFont("Arial", 28))
        icon_label.setStyleSheet("background: transparent;")
        header_layout.addWidget(icon_label)
        
        title = QLabel("Change Security Method")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        title.setStyleSheet(f"color: {BUTTON_COLOR}; letter-spacing: 0.5px; background: transparent;")
        title.setWordWrap(True)
        header_layout.addWidget(title, 1)
        header_layout.addStretch()
        
        layout.addLayout(header_layout)
        
        # Current method display with pill background
        current_label = QLabel(f"Current: {current_method.upper()}")
        current_label.setFont(QFont("Arial", 12, QFont.Bold))
        current_label.setStyleSheet(f"""
            color: {TEXT_COLOR};
            background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                       stop:0 rgba(82, 255, 168, 0.12), stop:1 rgba(82, 255, 168, 0.06));
            padding: 10px 18px;
            border-radius: 12px;
            border: 1px solid rgba(82, 255, 168, 0.2);
        """)
        layout.addWidget(current_label)
        
        layout.addSpacing(12)
        
        # Determine new method (opposite of current)
        new_method = "password" if current_method == "pin" else "pin"
        new_method_display = "Password" if new_method == "password" else "PIN"
        new_method_icon = "🔑" if new_method == "password" else "🔢"
        new_method_desc = "minimum 8 characters" if new_method == "password" else "4-6 digits"
        
        # New method display
        method_label = QLabel(f"Changing to: {new_method_icon} {new_method_display.upper()} ({new_method_desc})")
        method_label.setFont(QFont("Arial", 12, QFont.Bold))
        method_label.setStyleSheet(f"""
            color: {TEXT_COLOR};
            background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                       stop:0 rgba(82, 255, 168, 0.12), stop:1 rgba(82, 255, 168, 0.06));
            padding: 12px 18px;
            border-radius: 12px;
            border: 1px solid rgba(82, 255, 168, 0.2);
        """)
        method_label.setWordWrap(True)
        layout.addWidget(method_label)
        
        layout.addSpacing(12)
        
        # Current credential verification
        verify_label = QLabel(f"Enter your current {current_method.upper()}:")
        verify_label.setFont(QFont("Arial", 12, QFont.Bold))
        verify_label.setStyleSheet(f"color: {TEXT_COLOR}; background: transparent;")
        layout.addWidget(verify_label)
        
        current_input = QLineEdit()
        current_input.setEchoMode(QLineEdit.Password)
        current_input.setPlaceholderText(f"Current {current_method.upper()}")
        current_input.setFixedHeight(44)
        current_input.setStyleSheet(f"""
            QLineEdit {{
                color: {TEXT_COLOR};
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(34, 34, 34, 0.9), stop:1 rgba(28, 28, 28, 0.85));
                border: 2px solid rgba(82, 255, 168, 0.2);
                border-radius: 12px;
                padding: 10px 14px;
                font-size: 13px;
            }}
            QLineEdit:focus {{
                border: 2px solid rgba(82, 255, 168, 0.5);
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(40, 40, 40, 0.95), stop:1 rgba(32, 32, 32, 0.9));
            }}
        """)
        layout.addWidget(current_input)
        
        layout.addSpacing(6)
        
        # New credential input
        new_label = QLabel("Enter new credential:")
        new_label.setFont(QFont("Arial", 12, QFont.Bold))
        new_label.setStyleSheet(f"color: {TEXT_COLOR}; background: transparent;")
        layout.addWidget(new_label)
        
        new_input = QLineEdit()
        new_input.setEchoMode(QLineEdit.Password)
        new_input.setPlaceholderText("New credential")
        new_input.setFixedHeight(44)
        new_input.setStyleSheet(f"""
            QLineEdit {{
                color: {TEXT_COLOR};
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(34, 34, 34, 0.9), stop:1 rgba(28, 28, 28, 0.85));
                border: 2px solid rgba(82, 255, 168, 0.2);
                border-radius: 12px;
                padding: 10px 14px;
                font-size: 13px;
            }}
            QLineEdit:focus {{
                border: 2px solid rgba(82, 255, 168, 0.5);
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(40, 40, 40, 0.95), stop:1 rgba(32, 32, 32, 0.9));
            }}
        """)
        layout.addWidget(new_input)
        
        layout.addSpacing(6)
        
        # Confirm credential input
        confirm_label = QLabel("Confirm new credential:")
        confirm_label.setFont(QFont("Arial", 12, QFont.Bold))
        confirm_label.setStyleSheet(f"color: {TEXT_COLOR}; background: transparent;")
        layout.addWidget(confirm_label)
        
        confirm_input = QLineEdit()
        confirm_input.setEchoMode(QLineEdit.Password)
        confirm_input.setPlaceholderText("Confirm new credential")
        confirm_input.setFixedHeight(44)
        confirm_input.setStyleSheet(f"""
            QLineEdit {{
                color: {TEXT_COLOR};
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(34, 34, 34, 0.9), stop:1 rgba(28, 28, 28, 0.85));
                border: 2px solid rgba(82, 255, 168, 0.2);
                border-radius: 12px;
                padding: 10px 14px;
                font-size: 13px;
            }}
            QLineEdit:focus {{
                border: 2px solid rgba(82, 255, 168, 0.5);
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(40, 40, 40, 0.95), stop:1 rgba(32, 32, 32, 0.9));
            }}
        """)
        layout.addWidget(confirm_input)
        
        # Message label
        msg_label = QLabel("")
        msg_label.setFont(QFont("Arial", 11, QFont.Bold))
        msg_label.setStyleSheet("color: #FF6B6B; background: transparent;")
        msg_label.setWordWrap(True)
        layout.addWidget(msg_label)
        
        layout.addSpacing(8)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFixedHeight(48)
        cancel_btn.setFixedWidth(120)
        cancel_btn.setCursor(Qt.PointingHandCursor)
        cancel_btn.setStyleSheet(f"""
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
        cancel_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(cancel_btn)
        
        btn_layout.addStretch()
        
        save_btn = QPushButton("✓ Change Method")
        save_btn.setFixedHeight(48)
        save_btn.setFixedWidth(160)
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.setStyleSheet(f"""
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
        
        def handle_change():
            # Verify current credential
            current_cred = current_input.text()
            if not current_cred:
                msg_label.setText("Please enter your current credential")
                return
            
            is_valid, _ = UserConfig.verify_credential(current_cred)
            if not is_valid:
                msg_label.setText("Current credential is incorrect")
                return
            
            # Validate new credential
            new_cred = new_input.text()
            confirm_cred = confirm_input.text()
            
            if not new_cred or not confirm_cred:
                msg_label.setText("Please fill in all fields")
                return
            
            if new_cred != confirm_cred:
                msg_label.setText("New credentials do not match")
                return
            
            # Validate based on new method (opposite of current)
            if new_method == "pin":
                if not new_cred.isdigit():
                    msg_label.setText("PIN must contain only digits")
                    return
                if len(new_cred) < 4 or len(new_cred) > 6:
                    msg_label.setText("PIN must be 4-6 digits")
                    return
            else:
                if len(new_cred) < 8:
                    msg_label.setText("Password must be at least 8 characters")
                    return
            
            # Get current passphrase
            _, passphrase = UserConfig.verify_credential(current_cred)
            if not passphrase:
                msg_label.setText("Unable to retrieve passphrase")
                return
            
            # Update user config with new method and credential
            try:
                encrypted_passphrase = UserConfig._encrypt_passphrase(passphrase, new_cred)
                user_data = UserConfig._load_user()
                user_data["security_method"] = new_method
                user_data["credential_hash"] = UserConfig.hash_credential(new_cred)
                user_data["encrypted_passphrase"] = encrypted_passphrase
                UserConfig._save_user(user_data)
                
                dialog.accept()
                self.show_message(f"✓ Security method changed to {new_method.upper()}", "success")
                self.refresh_user_info()
            except Exception as e:
                msg_label.setText(f"Error: {str(e)}")
        
        save_btn.clicked.connect(handle_change)
        btn_layout.addWidget(save_btn)
        
        layout.addLayout(btn_layout)
        
        dialog.exec_()
    
    def change_credentials(self):
        """Change user credentials."""
        from PyQt5.QtWidgets import QDialog, QLineEdit
        
        user_config = UserConfig.get_user_config()
        if not user_config:
            self.show_message("✗ Unable to load user configuration", "error")
            return
        
        method = user_config.get("security_method", "pin")
        method_upper = method.upper()
        
        # Create dialog with modern styling
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Update {method_upper}")
        dialog.setFixedWidth(480)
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
        
        # Header with icon
        header_layout = QHBoxLayout()
        header_layout.setSpacing(12)
        
        icon_emoji = "🔢" if method == "pin" else "🔑"
        icon_label = QLabel(icon_emoji)
        icon_label.setFont(QFont("Arial", 28))
        icon_label.setStyleSheet("background: transparent;")
        header_layout.addWidget(icon_label)
        
        title = QLabel(f"Update {method_upper}")
        title.setFont(QFont("Arial", 20, QFont.Bold))
        title.setStyleSheet(f"color: {BUTTON_COLOR}; letter-spacing: 0.6px; background: transparent;")
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        layout.addLayout(header_layout)
        
        desc = QLabel(f"Enter your current and new {method_upper}")
        desc.setFont(QFont("Arial", 12))
        desc.setStyleSheet(f"""
            color: {TEXT_COLOR};
            background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                       stop:0 rgba(82, 255, 168, 0.12), stop:1 rgba(82, 255, 168, 0.06));
            padding: 10px 18px;
            border-radius: 12px;
            border: 1px solid rgba(82, 255, 168, 0.2);
        """)
        layout.addWidget(desc)
        
        layout.addSpacing(12)
        
        # Current credential
        current_label = QLabel(f"Current {method_upper}:")
        current_label.setFont(QFont("Arial", 12, QFont.Bold))
        current_label.setStyleSheet(f"color: {TEXT_COLOR}; background: transparent;")
        layout.addWidget(current_label)
        
        current_input = QLineEdit()
        current_input.setEchoMode(QLineEdit.Password)
        current_input.setPlaceholderText(f"Enter current {method_upper}")
        current_input.setFixedHeight(44)
        current_input.setStyleSheet(f"""
            QLineEdit {{
                color: {TEXT_COLOR};
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(34, 34, 34, 0.9), stop:1 rgba(28, 28, 28, 0.85));
                border: 2px solid rgba(82, 255, 168, 0.2);
                border-radius: 12px;
                padding: 10px 14px;
                font-size: 13px;
            }}
            QLineEdit:focus {{
                border: 2px solid rgba(82, 255, 168, 0.5);
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(40, 40, 40, 0.95), stop:1 rgba(32, 32, 32, 0.9));
            }}
        """)
        layout.addWidget(current_input)
        
        layout.addSpacing(6)
        
        # New credential
        new_label = QLabel(f"New {method_upper}:")
        new_label.setFont(QFont("Arial", 12, QFont.Bold))
        new_label.setStyleSheet(f"color: {TEXT_COLOR}; background: transparent;")
        layout.addWidget(new_label)
        
        new_input = QLineEdit()
        new_input.setEchoMode(QLineEdit.Password)
        new_input.setPlaceholderText(f"Enter new {method_upper}")
        new_input.setFixedHeight(44)
        new_input.setStyleSheet(f"""
            QLineEdit {{
                color: {TEXT_COLOR};
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(34, 34, 34, 0.9), stop:1 rgba(28, 28, 28, 0.85));
                border: 2px solid rgba(82, 255, 168, 0.2);
                border-radius: 12px;
                padding: 10px 14px;
                font-size: 13px;
            }}
            QLineEdit:focus {{
                border: 2px solid rgba(82, 255, 168, 0.5);
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(40, 40, 40, 0.95), stop:1 rgba(32, 32, 32, 0.9));
            }}
        """)
        layout.addWidget(new_input)
        
        layout.addSpacing(6)
        
        # Confirm credential
        confirm_label = QLabel(f"Confirm {method_upper}:")
        confirm_label.setFont(QFont("Arial", 12, QFont.Bold))
        confirm_label.setStyleSheet(f"color: {TEXT_COLOR}; background: transparent;")
        layout.addWidget(confirm_label)
        
        confirm_input = QLineEdit()
        confirm_input.setEchoMode(QLineEdit.Password)
        confirm_input.setPlaceholderText(f"Confirm new {method_upper}")
        confirm_input.setFixedHeight(44)
        confirm_input.setStyleSheet(f"""
            QLineEdit {{
                color: {TEXT_COLOR};
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(34, 34, 34, 0.9), stop:1 rgba(28, 28, 28, 0.85));
                border: 2px solid rgba(82, 255, 168, 0.2);
                border-radius: 12px;
                padding: 10px 14px;
                font-size: 13px;
            }}
            QLineEdit:focus {{
                border: 2px solid rgba(82, 255, 168, 0.5);
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(40, 40, 40, 0.95), stop:1 rgba(32, 32, 32, 0.9));
            }}
        """)
        layout.addWidget(confirm_input)
        
        # Message label
        msg_label = QLabel("")
        msg_label.setFont(QFont("Arial", 11, QFont.Bold))
        msg_label.setStyleSheet("color: #FF6B6B; background: transparent;")
        msg_label.setWordWrap(True)
        layout.addWidget(msg_label)
        
        layout.addSpacing(8)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFixedHeight(48)
        cancel_btn.setFixedWidth(120)
        cancel_btn.setCursor(Qt.PointingHandCursor)
        cancel_btn.setStyleSheet(f"""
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
        cancel_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(cancel_btn)
        
        btn_layout.addStretch()
        
        update_btn = QPushButton("✓ Update")
        update_btn.setFixedHeight(48)
        update_btn.setFixedWidth(140)
        update_btn.setCursor(Qt.PointingHandCursor)
        update_btn.setStyleSheet(f"""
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
        
        def handle_update():
            # Verify current credential
            current_cred = current_input.text()
            if not current_cred:
                msg_label.setText("Please enter your current credential")
                return
            
            is_valid, passphrase = UserConfig.verify_credential(current_cred)
            if not is_valid:
                msg_label.setText("Current credential is incorrect")
                return
            
            # Validate new credential
            new_cred = new_input.text()
            confirm_cred = confirm_input.text()
            
            if not new_cred or not confirm_cred:
                msg_label.setText("Please fill in all fields")
                return
            
            if new_cred != confirm_cred:
                msg_label.setText("New credentials do not match")
                return
            
            # Validate based on type
            if method == "pin":
                if not new_cred.isdigit() or len(new_cred) < 4 or len(new_cred) > 6:
                    msg_label.setText("PIN must be 4-6 digits")
                    return
            else:
                if len(new_cred) < 8:
                    msg_label.setText("Password must be at least 8 characters")
                    return
            
            # Update user config
            try:
                encrypted_passphrase = UserConfig._encrypt_passphrase(passphrase, new_cred)
                user_data = UserConfig._load_user()
                user_data["credential_hash"] = UserConfig.hash_credential(new_cred)
                user_data["encrypted_passphrase"] = encrypted_passphrase
                UserConfig._save_user(user_data)
                
                dialog.accept()
                self.show_message(f"✓ {method_upper} updated successfully", "success")
            except Exception as e:
                msg_label.setText(f"Error: {str(e)}")
        
        update_btn.clicked.connect(handle_update)
        btn_layout.addWidget(update_btn)
        
        layout.addLayout(btn_layout)
        
        dialog.exec_()
    
    def clear_vault(self):
        """Clear all files from vault."""
        from PyQt5.QtWidgets import QDialog, QPushButton as QPBtn
        
        # Create custom dialog with modern styling
        dialog = QDialog(self)
        dialog.setWindowTitle("Clear Vault")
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
        
        # Warning icon and title
        title_layout = QHBoxLayout()
        title_layout.setSpacing(14)
        
        warning_icon = QLabel("⚠️")
        warning_icon.setFont(QFont("Segoe UI Emoji", 36))
        warning_icon.setStyleSheet("background: transparent;")
        title_layout.addWidget(warning_icon)
        
        title = QLabel("Clear All Files")
        title.setFont(QFont("Arial", 20, QFont.Bold))
        title.setStyleSheet(f"color: #FF6B6B; letter-spacing: 0.6px; background: transparent;")
        title_layout.addWidget(title)
        title_layout.addStretch()
        layout.addLayout(title_layout)
        
        layout.addSpacing(6)
        
        # Warning message with background
        msg = QLabel(
            "Are you sure you want to delete ALL encrypted files from the vault?\n\n"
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
        
        no_btn = QPBtn("Cancel")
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
        
        yes_btn = QPBtn("🗑️ Yes, Delete All")
        yes_btn.setFixedHeight(48)
        yes_btn.setFixedWidth(180)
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
        
        if reply == QDialog.Accepted:
            try:
                # Delete vault directory
                if FileEncryption.VAULT_DIR.exists():
                    shutil.rmtree(FileEncryption.VAULT_DIR)
                
                # Delete metadata
                if FileEncryption.METADATA_FILE.exists():
                    FileEncryption.METADATA_FILE.unlink()
                
                # Recreate vault directory structure
                FileEncryption.VAULT_DIR.mkdir(parents=True, exist_ok=True)
                for category in FileEncryption.CATEGORIES:
                    (FileEncryption.VAULT_DIR / category).mkdir(exist_ok=True)
                
                self.show_message("✓ Vault cleared successfully - All files deleted", "success")
                
                # Refresh vault page if parent has one
                if hasattr(self.parent_screen, 'vault_page'):
                    self.parent_screen.vault_page.refresh_display()
            except Exception as e:
                self.show_message(f"✗ Error clearing vault: {str(e)}", "error")
    
    def show_about(self):
        """Show about information."""
        from PyQt5.QtWidgets import QDialog
        
        # Create custom about dialog
        dialog = QDialog(self)
        dialog.setWindowTitle("About Hideio")
        dialog.setFixedWidth(550)
        dialog.setStyleSheet(f"""
            QDialog {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(18, 18, 18, 0.98), stop:1 rgba(12, 12, 12, 0.95));
                border: 2px solid rgba(82, 255, 168, 0.3);
                border-radius: 18px;
            }}
        """)
        
        layout = QVBoxLayout(dialog)
        layout.setSpacing(20)
        layout.setContentsMargins(32, 32, 32, 32)
        
        # Header with logo
        header_layout = QHBoxLayout()
        header_layout.setSpacing(14)
        
        logo_label = QLabel("🔒")
        logo_label.setFont(QFont("Arial", 42))
        logo_label.setStyleSheet("background: transparent;")
        header_layout.addWidget(logo_label)
        
        title_layout = QVBoxLayout()
        title_layout.setSpacing(4)
        
        app_name = QLabel("Hide.io")
        app_name.setFont(QFont("Arial", 24, QFont.Bold))
        app_name.setStyleSheet(f"color: {BUTTON_COLOR}; letter-spacing: 1.0px; background: transparent;")
        title_layout.addWidget(app_name)
        
        version = QLabel("Version 1.0")
        version.setFont(QFont("Arial", 11))
        version.setStyleSheet(f"color: {TEXT_COLOR}; opacity: 0.7; background: transparent;")
        title_layout.addWidget(version)
        
        header_layout.addLayout(title_layout)
        header_layout.addStretch()
        
        layout.addLayout(header_layout)
        
        # Subtitle
        subtitle = QLabel("Secure File Encryption Application")
        subtitle.setFont(QFont("Arial", 13, QFont.Bold))
        subtitle.setStyleSheet(f"""
            color: {TEXT_COLOR};
            background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                       stop:0 rgba(82, 255, 168, 0.12), stop:1 rgba(82, 255, 168, 0.06));
            padding: 12px 18px;
            border-radius: 12px;
            border: 1px solid rgba(82, 255, 168, 0.2);
        """)
        subtitle.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle)
        
        # Description
        desc = QLabel("Hideio provides military-grade encryption to protect your sensitive files with industry-standard cryptography.")
        desc.setFont(QFont("Arial", 12))
        desc.setStyleSheet(f"color: {TEXT_COLOR}; line-height: 1.5; background: transparent;")
        desc.setWordWrap(True)
        layout.addWidget(desc)
        
        layout.addSpacing(6)
        
        # Features section
        features_frame = QFrame()
        features_frame.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(28, 28, 28, 0.7), stop:1 rgba(21, 21, 21, 0.65));
                border: 1px solid rgba(82, 255, 168, 0.15);
                border-radius: 14px;
            }}
        """)
        features_layout = QVBoxLayout(features_frame)
        features_layout.setContentsMargins(20, 18, 20, 18)
        features_layout.setSpacing(12)
        
        features_title = QLabel("✨ Key Features")
        features_title.setFont(QFont("Arial", 13, QFont.Bold))
        features_title.setStyleSheet(f"color: {BUTTON_COLOR}; background: transparent;")
        features_layout.addWidget(features_title)
        
        features = [
            "• AES-256 encryption (Fernet)",
            "• Passphrase-based protection",
            "• Encrypted filename storage",
            "• Smart file categorization",
            "• Zero data collection"
        ]
        
        for feature in features:
            feature_label = QLabel(feature)
            feature_label.setFont(QFont("Arial", 11))
            feature_label.setStyleSheet(f"color: {TEXT_COLOR}; background: transparent; padding-left: 8px;")
            features_layout.addWidget(feature_label)
        
        layout.addWidget(features_frame)
        
        # Security section
        security_frame = QFrame()
        security_frame.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(28, 28, 28, 0.7), stop:1 rgba(21, 21, 21, 0.65));
                border: 1px solid rgba(82, 255, 168, 0.15);
                border-radius: 14px;
            }}
        """)
        security_layout = QVBoxLayout(security_frame)
        security_layout.setContentsMargins(20, 18, 20, 18)
        security_layout.setSpacing(10)
        
        security_title = QLabel("🔐 Security")
        security_title.setFont(QFont("Arial", 13, QFont.Bold))
        security_title.setStyleSheet(f"color: {BUTTON_COLOR}; background: transparent;")
        security_layout.addWidget(security_title)
        
        security_desc = QLabel("Your passphrase is encrypted with your credential and never stored in plain text. All files use SHA-256 key derivation for maximum security.")
        security_desc.setFont(QFont("Arial", 11))
        security_desc.setStyleSheet(f"color: {TEXT_COLOR}; background: transparent; line-height: 1.5; padding-left: 8px;")
        security_desc.setWordWrap(True)
        security_layout.addWidget(security_desc)
        
        layout.addWidget(security_frame)
        
        layout.addSpacing(8)
        
        # Close button
        close_btn = QPushButton("✓ Got it")
        close_btn.setFixedHeight(48)
        close_btn.setFixedWidth(140)
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.setStyleSheet(f"""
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
        close_btn.clicked.connect(dialog.accept)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_layout.addWidget(close_btn)
        btn_layout.addStretch()
        
        layout.addLayout(btn_layout)
        
        dialog.exec_()
    
    def show_message(self, text, msg_type="success"):
        """Show a temporary message."""
        colors = {
            "success": "#51CF66",
            "error": "#FF6B6B",
            "info": "#4A90E2"
        }
        self.message_label.setStyleSheet(
            f"color: {colors.get(msg_type, colors['success'])}; font-weight: bold;"
        )
        self.message_label.setText(text)
        
        # Clear message after delay
        from PyQt5.QtCore import QTimer
        QTimer.singleShot(3000, lambda: self.message_label.setText(""))
