from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QVBoxLayout, QPushButton, QHBoxLayout,
    QMessageBox, QStackedWidget
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from utils.constants import (
    BACKGROUND_COLOR, TEXT_COLOR, BUTTON_COLOR, BUTTON_HOVER_COLOR,
    BORDER_COLOR, BUTTON_RADIUS
)
from utils.user_config import UserConfig
from utils.auth_logger import AuthLogger


class AuthenticationScreen(QStackedWidget):
    """Authentication screen for registered users."""
    
    AUTH_METHOD = 0
    PASSPHRASE_AUTH = 1
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_app = parent
        self.security_method = None
        self.delete_confirmation_state = False  # Track if delete button was clicked once
        
        # Create steps
        self.method_screen = self._create_method_selection()
        self.passphrase_screen = self._create_passphrase_screen()
        
        # Add to stacked widget
        self.addWidget(self.method_screen)
        self.addWidget(self.passphrase_screen)
        
        self.setCurrentIndex(self.AUTH_METHOD)
    
    def _create_method_selection(self):
        """Create the authentication method selection screen."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(50, 50, 50, 50)
        layout.setSpacing(24)
        
        # Progress indicator
        dots_label = QLabel("● ● ●")
        dots_label.setFont(QFont("Arial", 14))
        dots_label.setStyleSheet(f"color: {BUTTON_COLOR}; background: transparent;")
        dots_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(dots_label)
        
        layout.addSpacing(10)
        
        # Premium header frame
        header_frame = QWidget()
        header_frame.setStyleSheet(f"""
            QWidget {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                           stop:0 rgba(82, 255, 168, 0.15), stop:1 rgba(82, 255, 168, 0.08));
                border-radius: 16px;
                border: 1px solid rgba(82, 255, 168, 0.25);
            }}
        """)
        
        # Add shadow
        try:
            from PyQt5.QtWidgets import QGraphicsDropShadowEffect
            from PyQt5.QtGui import QColor
            shadow = QGraphicsDropShadowEffect()
            shadow.setBlurRadius(20)
            shadow.setColor(QColor(0, 0, 0, 100))
            shadow.setOffset(0, 4)
            header_frame.setGraphicsEffect(shadow)
        except:
            pass
        
        header_layout = QVBoxLayout(header_frame)
        header_layout.setContentsMargins(28, 24, 28, 24)
        header_layout.setSpacing(12)
        
        # Lock icon and title
        title_layout = QHBoxLayout()
        title_layout.setSpacing(12)
        title_layout.setAlignment(Qt.AlignCenter)
        
        lock_label = QLabel("🔒")
        lock_label.setFont(QFont("Arial", 36))
        lock_label.setStyleSheet("background: transparent; border: none;")
        title_layout.addWidget(lock_label)
        
        title_label = QLabel("Hide.io")
        title_label.setFont(QFont("Arial", 32, QFont.Bold))
        title_label.setStyleSheet(f"color: {BUTTON_COLOR}; letter-spacing: 1.2px; background: transparent; border: none;")
        title_layout.addWidget(title_label)
        
        header_layout.addLayout(title_layout)
        
        # Subtitle
        subtitle_label = QLabel("Your files are encrypted and protected")
        subtitle_label.setFont(QFont("Arial", 12))
        subtitle_label.setStyleSheet(f"color: {TEXT_COLOR}; opacity: 0.75; background: transparent; border: none;")
        subtitle_label.setAlignment(Qt.AlignCenter)
        header_layout.addWidget(subtitle_label)
        
        layout.addWidget(header_frame)
        
        layout.addSpacing(28)
        
        # Get security method
        self.security_method = UserConfig.get_security_method()
        # print(self.security_method)
        
        if self.security_method == "pin":
            self._create_pin_auth(layout)
        elif self.security_method == "password":
            self._create_password_auth(layout)
        
        # Passphrase recovery option
        recovery_label = QLabel("Don't have access? Use your passphrase to recover.")
        recovery_label.setFont(QFont("Arial", 11))
        recovery_label.setStyleSheet(f"color: {TEXT_COLOR}; opacity: 0.7; background: transparent;")
        recovery_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(recovery_label)
        
        passphrase_button = QPushButton("🔐 Use Passphrase")
        passphrase_button.setFixedHeight(48)
        passphrase_button.setCursor(Qt.PointingHandCursor)
        passphrase_button.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(51, 51, 51, 0.9), stop:1 rgba(40, 40, 40, 0.85));
                color: {TEXT_COLOR};
                border-radius: 12px;
                border: 2px solid rgba(82, 255, 168, 0.2);
                font-weight: bold;
                font-size: 14px;
                letter-spacing: 0.4px;
            }}
            QPushButton:hover {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(68, 68, 68, 0.95), stop:1 rgba(55, 55, 55, 0.9));
                border: 2px solid rgba(82, 255, 168, 0.4);
            }}
        """)
        passphrase_button.clicked.connect(self.show_passphrase_screen)
        layout.addWidget(passphrase_button)
        
        layout.addStretch()
        
        return widget
    
    def _create_pin_auth(self, layout):
        """Create PIN authentication fields."""
        title = QLabel("🔢 Enter Your PIN")
        title.setFont(QFont("Arial", 20, QFont.Bold))
        title.setStyleSheet(f"color: {TEXT_COLOR}; background: transparent;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        layout.addSpacing(24)
        
        # PIN input
        pin_label = QLabel("PIN")
        pin_label.setFont(QFont("Arial", 12, QFont.Bold))
        pin_label.setStyleSheet(f"color: {TEXT_COLOR}; background: transparent;")
        layout.addWidget(pin_label)
        
        self.credential_input = QLineEdit()
        self.credential_input.setPlaceholderText("Enter your PIN")
        self.credential_input.setEchoMode(QLineEdit.Password)
        self.credential_input.setFixedHeight(48)
        self.credential_input.setStyleSheet(f"""
            QLineEdit {{
                color: {TEXT_COLOR};
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(34, 34, 34, 0.9), stop:1 rgba(28, 28, 28, 0.85));
                border: 2px solid rgba(82, 255, 168, 0.2);
                border-radius: 12px;
                padding: 10px 14px;
                font-size: 14px;
                letter-spacing: 0.3px;
            }}
            QLineEdit:focus {{
                border: 2px solid rgba(82, 255, 168, 0.5);
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(40, 40, 40, 0.95), stop:1 rgba(32, 32, 32, 0.9));
            }}
        """)
        layout.addWidget(self.credential_input)
        
        # Message label
        self.message_label = QLabel("")
        self.message_label.setFont(QFont("Arial", 12, QFont.Bold))
        self.message_label.setStyleSheet("color: #FF6B6B; font-weight: bold; background: transparent;")
        self.message_label.setAlignment(Qt.AlignCenter)
        self.message_label.setWordWrap(True)
        layout.addWidget(self.message_label)
        
        layout.addSpacing(20)
        
        # Login button
        login_button = QPushButton("🔓 Unlock")
        login_button.setFixedHeight(50)
        login_button.setCursor(Qt.PointingHandCursor)
        login_button.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 {BUTTON_COLOR}, stop:1 rgba(82, 255, 168, 0.85));
                color: #000000;
                border-radius: 12px;
                font-weight: bold;
                font-size: 15px;
                border: 1px solid rgba(255,255,255,0.15);
                letter-spacing: 0.5px;
            }}
            QPushButton:hover {{
                background: {BUTTON_HOVER_COLOR};
            }}
        """)
        login_button.clicked.connect(self.verify_credential)
        layout.addWidget(login_button)
    
    def _create_password_auth(self, layout):
        """Create password authentication fields."""
        title = QLabel("🔑 Enter Your Password")
        title.setFont(QFont("Arial", 20, QFont.Bold))
        title.setStyleSheet(f"color: {TEXT_COLOR}; background: transparent;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        layout.addSpacing(24)
        
        # Password input
        password_label = QLabel("Password")
        password_label.setFont(QFont("Arial", 12, QFont.Bold))
        password_label.setStyleSheet(f"color: {TEXT_COLOR}; background: transparent;")
        layout.addWidget(password_label)
        
        self.credential_input = QLineEdit()
        self.credential_input.setPlaceholderText("Enter your password")
        self.credential_input.setEchoMode(QLineEdit.Password)
        self.credential_input.setFixedHeight(48)
        self.credential_input.setStyleSheet(f"""
            QLineEdit {{
                color: {TEXT_COLOR};
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(34, 34, 34, 0.9), stop:1 rgba(28, 28, 28, 0.85));
                border: 2px solid rgba(82, 255, 168, 0.2);
                border-radius: 12px;
                padding: 10px 14px;
                font-size: 14px;
                letter-spacing: 0.3px;
            }}
            QLineEdit:focus {{
                border: 2px solid rgba(82, 255, 168, 0.5);
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(40, 40, 40, 0.95), stop:1 rgba(32, 32, 32, 0.9));
            }}
        """)
        layout.addWidget(self.credential_input)
        
        # Message label
        self.message_label = QLabel("")
        self.message_label.setFont(QFont("Arial", 12, QFont.Bold))
        self.message_label.setStyleSheet("color: #FF6B6B; font-weight: bold; background: transparent;")
        self.message_label.setAlignment(Qt.AlignCenter)
        self.message_label.setWordWrap(True)
        layout.addWidget(self.message_label)
        
        layout.addSpacing(20)
        
        # Login button
        login_button = QPushButton("🔓 Unlock")
        login_button.setFixedHeight(50)
        login_button.setCursor(Qt.PointingHandCursor)
        login_button.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 {BUTTON_COLOR}, stop:1 rgba(82, 255, 168, 0.85));
                color: #000000;
                border-radius: 12px;
                font-weight: bold;
                font-size: 15px;
                border: 1px solid rgba(255,255,255,0.15);
                letter-spacing: 0.5px;
            }}
            QPushButton:hover {{
                background: {BUTTON_HOVER_COLOR};
            }}
        """)
        login_button.clicked.connect(self.verify_credential)
        layout.addWidget(login_button)
    
    def _create_passphrase_screen(self):
        """Create the passphrase recovery screen."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(50, 50, 50, 50)
        layout.setSpacing(24)
        
        # Progress indicator
        dots_label = QLabel("● ● ●")
        dots_label.setFont(QFont("Arial", 14))
        dots_label.setStyleSheet(f"color: {BUTTON_COLOR}; background: transparent;")
        dots_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(dots_label)
        
        layout.addSpacing(10)
        
        # Premium header frame
        header_frame = QWidget()
        header_frame.setStyleSheet(f"""
            QWidget {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                           stop:0 rgba(82, 255, 168, 0.15), stop:1 rgba(82, 255, 168, 0.08));
                border-radius: 16px;
                border: 1px solid rgba(82, 255, 168, 0.25);
            }}
        """)
        
        # Add shadow
        try:
            from PyQt5.QtWidgets import QGraphicsDropShadowEffect
            from PyQt5.QtGui import QColor
            shadow = QGraphicsDropShadowEffect()
            shadow.setBlurRadius(20)
            shadow.setColor(QColor(0, 0, 0, 100))
            shadow.setOffset(0, 4)
            header_frame.setGraphicsEffect(shadow)
        except:
            pass
        
        header_layout = QVBoxLayout(header_frame)
        header_layout.setContentsMargins(28, 24, 28, 24)
        header_layout.setSpacing(12)
        
        # Title
        title_label = QLabel("🔐 Account Recovery")
        title_label.setFont(QFont("Arial", 24, QFont.Bold))
        title_label.setStyleSheet(f"color: {BUTTON_COLOR}; background: transparent; border: none;")
        title_label.setAlignment(Qt.AlignCenter)
        header_layout.addWidget(title_label)
        
        # Subtitle
        subtitle_label = QLabel("Enter your encryption passphrase to recover or create a new account")
        subtitle_label.setFont(QFont("Arial", 12))
        subtitle_label.setStyleSheet(f"color: {TEXT_COLOR}; opacity: 0.75; background: transparent; border: none;")
        subtitle_label.setAlignment(Qt.AlignCenter)
        subtitle_label.setWordWrap(True)
        header_layout.addWidget(subtitle_label)
        
        layout.addWidget(header_frame)
        
        layout.addSpacing(28)
        
        # Passphrase input
        passphrase_label = QLabel("Encryption Passphrase")
        passphrase_label.setFont(QFont("Arial", 12, QFont.Bold))
        passphrase_label.setStyleSheet(f"color: {TEXT_COLOR}; background: transparent;")
        layout.addWidget(passphrase_label)
        
        self.passphrase_input = QLineEdit()
        self.passphrase_input.setPlaceholderText("Enter your encryption passphrase")
        self.passphrase_input.setFixedHeight(48)
        self.passphrase_input.setStyleSheet(f"""
            QLineEdit {{
                color: {BUTTON_COLOR};
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(26, 26, 26, 0.9), stop:1 rgba(20, 20, 20, 0.85));
                border: 2px solid rgba(82, 255, 168, 0.3);
                border-radius: 12px;
                padding: 10px 14px;
                font-size: 13px;
                font-family: 'Courier New', monospace;
                font-weight: bold;
                letter-spacing: 0.5px;
            }}
            QLineEdit:focus {{
                border: 2px solid rgba(82, 255, 168, 0.5);
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(30, 30, 30, 0.95), stop:1 rgba(24, 24, 24, 0.9));
            }}
        """)
        layout.addWidget(self.passphrase_input)
        
        # Message label
        self.passphrase_message_label = QLabel("")
        self.passphrase_message_label.setFont(QFont("Arial", 12, QFont.Bold))
        self.passphrase_message_label.setStyleSheet("color: #FF6B6B; font-weight: bold; background: transparent;")
        self.passphrase_message_label.setAlignment(Qt.AlignCenter)
        self.passphrase_message_label.setWordWrap(True)
        layout.addWidget(self.passphrase_message_label)
        
        layout.addStretch()
        
        # Buttons
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(14)
        
        back_button = QPushButton("← Back")
        back_button.setFixedSize(140, 52)
        back_button.setCursor(Qt.PointingHandCursor)
        back_button.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(51, 51, 51, 0.9), stop:1 rgba(40, 40, 40, 0.85));
                color: {TEXT_COLOR};
                border-radius: 12px;
                border: 2px solid rgba(82, 255, 168, 0.2);
                font-weight: bold;
                font-size: 15px;
                letter-spacing: 0.5px;
            }}
            QPushButton:hover {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(68, 68, 68, 0.95), stop:1 rgba(55, 55, 55, 0.9));
                border: 2px solid rgba(82, 255, 168, 0.4);
            }}
        """)
        back_button.clicked.connect(self.show_auth_screen)
        
        recover_button = QPushButton("✓ Recover Account")
        recover_button.setFixedSize(190, 52)
        recover_button.setCursor(Qt.PointingHandCursor)
        recover_button.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 {BUTTON_COLOR}, stop:1 rgba(82, 255, 168, 0.85));
                color: #000000;
                border-radius: 12px;
                font-weight: bold;
                font-size: 15px;
                border: 1px solid rgba(255,255,255,0.15);
                letter-spacing: 0.5px;
            }}
            QPushButton:hover {{
                background: {BUTTON_HOVER_COLOR};
            }}
        """)
        recover_button.clicked.connect(self.verify_passphrase)
        
        buttons_layout.addWidget(back_button)
        buttons_layout.addStretch()
        buttons_layout.addWidget(recover_button)
        
        layout.addLayout(buttons_layout)
        
        layout.addSpacing(20)
        
        # Separator
        separator_label = QLabel("───────────  OR  ───────────")
        separator_label.setStyleSheet(f"color: {TEXT_COLOR}; opacity: 0.5; background: transparent;")
        separator_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(separator_label)
        
        layout.addSpacing(20)
        
        # Reset account button
        reset_label = QLabel("Forgot your passphrase? You can delete this account and create a new one")
        reset_label.setFont(QFont("Arial", 11))
        reset_label.setStyleSheet(f"color: {TEXT_COLOR}; opacity: 0.7; background: transparent;")
        reset_label.setAlignment(Qt.AlignCenter)
        reset_label.setWordWrap(True)
        layout.addWidget(reset_label)
        
        # Warning label
        warning_label = QLabel("⚠️ WARNING: This will permanently delete your account and all encrypted files will be unrecoverable!")
        warning_label.setFont(QFont("Arial", 10, QFont.Bold))
        warning_label.setStyleSheet("color: #FF6B6B; background: transparent; border: none;")
        warning_label.setAlignment(Qt.AlignCenter)
        warning_label.setWordWrap(True)
        layout.addWidget(warning_label)
        
        layout.addSpacing(10)
        
        # Center the delete button with double-click confirmation
        delete_button_layout = QHBoxLayout()
        delete_button_layout.addStretch()
        
        self.reset_button = QPushButton("🗑️ Delete Account & Create New")
        self.reset_button.setFixedSize(260, 48)
        self.reset_button.setCursor(Qt.PointingHandCursor)
        self.reset_button.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(120, 40, 40, 0.8), stop:1 rgba(100, 30, 30, 0.75));
                color: rgba(255, 180, 180, 0.9);
                border-radius: 12px;
                border: 1px solid rgba(255, 107, 107, 0.25);
                font-weight: normal;
                font-size: 13px;
                letter-spacing: 0.3px;
            }}
            QPushButton:hover {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(170, 51, 51, 0.9), stop:1 rgba(150, 40, 40, 0.85));
                border: 1px solid rgba(255, 107, 107, 0.4);
                color: white;
            }}
        """)
        self.reset_button.clicked.connect(self.confirm_and_reset_account)
        
        delete_button_layout.addWidget(self.reset_button)
        delete_button_layout.addStretch()
        
        layout.addLayout(delete_button_layout)
        
        return widget
    
    def verify_credential(self):
        """Verify the entered credential."""
        credential = self.credential_input.text()
        
        if not credential:
            self.message_label.setText("Please enter your credential!")
            return
        
        # Check if account is locked
        username = "system_user"  # Single user system
        is_locked, minutes_remaining = AuthLogger.is_account_locked(username)
        
        if is_locked:
            self.message_label.setStyleSheet("color: #FF6B6B; font-weight: bold;")
            self.message_label.setText(f"Account locked due to multiple failed attempts. Try again in {minutes_remaining} minutes.")
            AuthLogger.log_attempt(username, self.security_method, False, details=f"Login attempt blocked - account locked ({minutes_remaining} min remaining)")
            return
        
        is_valid, passphrase = UserConfig.verify_credential(credential)
        if is_valid:
            # Log successful login
            AuthLogger.log_attempt(username, self.security_method, True, details=f"Successful {self.security_method} authentication")
            
            # Clear failed attempts counter on successful login
            AuthLogger.clear_failed_attempts(username)
            
            # Credential is correct, pass decrypted passphrase
            if self.parent_app:
                self.parent_app.on_auth_complete(passphrase)
        else:
            # Log failed attempt
            AuthLogger.log_attempt(username, self.security_method, False, details=f"Invalid {self.security_method} entered")
            
            # Check how many failed attempts
            failed_count = AuthLogger.get_failed_attempts_count(username, 15)
            remaining_attempts = AuthLogger.MAX_FAILED_ATTEMPTS - failed_count
            
            self.message_label.setStyleSheet("color: #FF6B6B; font-weight: bold;")
            if remaining_attempts > 0:
                self.message_label.setText(f"Invalid credential. {remaining_attempts} attempts remaining before lockout.")
            else:
                self.message_label.setText(f"Account locked for {AuthLogger.LOCKOUT_DURATION_MINUTES} minutes due to multiple failed attempts.")
            
            self.credential_input.clear()
    
    def verify_passphrase(self):
        """Verify the passphrase."""
        passphrase = self.passphrase_input.text()
        
        if not passphrase:
            self.passphrase_message_label.setText("Please enter your passphrase!")
            return
        
        username = "system_user"
        
        if UserConfig.verify_passphrase(passphrase):
            # Log successful passphrase recovery
            AuthLogger.log_attempt(username, "passphrase", True, details="Successful account recovery via passphrase")
            
            # Clear failed attempts counter on successful passphrase login
            AuthLogger.clear_failed_attempts(username)
            
            self.passphrase_message_label.setStyleSheet("color: #51CF66; font-weight: bold;")
            self.passphrase_message_label.setText("Account recovered successfully!")
            
            if self.parent_app:
                # Pass the verified passphrase to the app
                self.parent_app.on_auth_complete(passphrase)
        else:
            # Log failed passphrase attempt
            AuthLogger.log_attempt(username, "passphrase", False, details="Invalid passphrase entered during recovery")
            
            self.passphrase_message_label.setStyleSheet("color: #FF6B6B; font-weight: bold;")
            self.passphrase_message_label.setText("Invalid passphrase!")
            self.passphrase_input.clear()
    
    def confirm_and_reset_account(self):
        """Handle delete account with double-click confirmation."""
        if not self.delete_confirmation_state:
            # First click - ask for confirmation
            self.delete_confirmation_state = True
            self.reset_button.setText("⚠️ Click Again to Confirm Deletion")
            self.reset_button.setStyleSheet(f"""
                QPushButton {{
                    background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                               stop:0 rgba(200, 50, 50, 0.95), stop:1 rgba(180, 40, 40, 0.9));
                    color: white;
                    border-radius: 12px;
                    border: 2px solid rgba(255, 107, 107, 0.6);
                    font-weight: bold;
                    font-size: 13px;
                    letter-spacing: 0.3px;
                }}
                QPushButton:hover {{
                    background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                               stop:0 rgba(230, 70, 70, 1), stop:1 rgba(210, 50, 50, 0.95));
                    border: 2px solid rgba(255, 107, 107, 0.8);
                }}
            """)
            
            # Reset confirmation state after 5 seconds if not clicked again
            from PyQt5.QtCore import QTimer
            QTimer.singleShot(5000, self.reset_delete_confirmation)
        else:
            # Second click - proceed with deletion
            self.reset_account()
    
    def reset_delete_confirmation(self):
        """Reset delete confirmation state back to initial."""
        if hasattr(self, 'reset_button'):
            self.delete_confirmation_state = False
            self.reset_button.setText("🗑️ Delete Account & Create New")
            self.reset_button.setStyleSheet(f"""
                QPushButton {{
                    background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                               stop:0 rgba(120, 40, 40, 0.8), stop:1 rgba(100, 30, 30, 0.75));
                    color: rgba(255, 180, 180, 0.9);
                    border-radius: 12px;
                    border: 1px solid rgba(255, 107, 107, 0.25);
                    font-weight: normal;
                    font-size: 13px;
                    letter-spacing: 0.3px;
                }}
                QPushButton:hover {{
                    background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                               stop:0 rgba(170, 51, 51, 0.9), stop:1 rgba(150, 40, 40, 0.85));
                    border: 1px solid rgba(255, 107, 107, 0.4);
                    color: white;
                }}
            """)
    
    def reset_account(self):
        """Delete current account and allow creation of new one."""
        if UserConfig.reset_user():
            self.passphrase_message_label.setStyleSheet("color: #51CF66; font-weight: bold;")
            self.passphrase_message_label.setText("Account deleted successfully! Redirecting to signup...")
            
            if self.parent_app:
                # Reload the app to show signup screen
                from PyQt5.QtCore import QTimer
                QTimer.singleShot(1500, self.parent_app._show_initial_screen)
        else:
            self.passphrase_message_label.setStyleSheet("color: #FF6B6B; font-weight: bold;")
            self.passphrase_message_label.setText("Failed to delete account. Please try again.")
    
    def show_passphrase_screen(self):
        """Show the passphrase recovery screen."""
        self.passphrase_input.clear()
        self.passphrase_message_label.setText("")
        self.delete_confirmation_state = False
        if hasattr(self, 'reset_button'):
            self.reset_delete_confirmation()
        self.setCurrentIndex(self.PASSPHRASE_AUTH)
    
    def show_auth_screen(self):
        """Show the authentication method screen."""
        self.setCurrentIndex(self.AUTH_METHOD)
        if hasattr(self, 'credential_input'):
            self.credential_input.clear()
            self.message_label.setText("")
    
    def clear_all(self):
        """Clear all fields and reset to main authentication screen."""
        # Clear credential inputs
        if hasattr(self, 'credential_input'):
            self.credential_input.clear()
        if hasattr(self, 'message_label'):
            self.message_label.setText("")
        
        # Clear passphrase inputs
        self.passphrase_input.clear()
        self.passphrase_message_label.setText("")
        
        # Always reset to the main authentication method screen (PIN/Password)
        self.setCurrentIndex(self.AUTH_METHOD)
        
        # Reload security method in case it changed
        self.security_method = UserConfig.get_security_method()

    def refresh_screen(self):
        """Refresh the authentication screen based on current security method."""
        self.clear_all()
        # Remove existing method screen
        self.removeWidget(self.method_screen)
        # Recreate method screen
        self.method_screen = self._create_method_selection()
        self.insertWidget(self.AUTH_METHOD, self.method_screen)
        self.setCurrentIndex(self.AUTH_METHOD)