from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QVBoxLayout, QPushButton, QHBoxLayout,
    QRadioButton, QButtonGroup, QMessageBox, QStackedWidget, QTextEdit, QCheckBox
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from utils.constants import (
    BACKGROUND_COLOR, TEXT_COLOR, BUTTON_COLOR, BUTTON_HOVER_COLOR,
    BORDER_COLOR, BUTTON_RADIUS
)
from utils.user_config import UserConfig
from utils.auth_logger import AuthLogger


class SignupScreen(QStackedWidget):
    """Multi-step sign-up screen matching the design mockup."""
    
    # Step indices
    STEP_SECURITY_METHOD = 0
    STEP_PIN = 1
    STEP_PASSWORD = 2
    STEP_PASSPHRASE = 3
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_app = parent
        self.security_method = None
        self.credential = None
        self.passphrase = None
        
        # Create steps
        self.step_security_method = self._create_security_method_step()
        self.step_pin = self._create_pin_step()
        self.step_password = self._create_password_step()
        self.step_passphrase = self._create_passphrase_step()
        
        # Add steps to stacked widget
        self.addWidget(self.step_security_method)
        self.addWidget(self.step_pin)
        self.addWidget(self.step_password)
        self.addWidget(self.step_passphrase)
        
        self.setCurrentIndex(self.STEP_SECURITY_METHOD)
    
    def _create_security_method_step(self):
        """Create the security method selection step."""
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
        
        # Security method section
        method_title = QLabel("Choose Security Method")
        method_title.setFont(QFont("Arial", 16, QFont.Bold))
        method_title.setStyleSheet(f"color: {TEXT_COLOR}; background: transparent;")
        layout.addWidget(method_title)
        
        layout.addSpacing(10)
        
        # PIN option card
        pin_frame = QWidget()
        pin_frame.setObjectName("SecurityCard")
        pin_frame.setCursor(Qt.PointingHandCursor)
        pin_frame.setStyleSheet(f"""
            QWidget#SecurityCard {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(28, 28, 28, 0.9), stop:1 rgba(21, 21, 21, 0.85));
                border: 2px solid rgba(82, 255, 168, 0.2);
                border-radius: 16px;
            }}
            QWidget#SecurityCard:hover {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(34, 34, 34, 0.95), stop:1 rgba(26, 26, 26, 0.9));
                border: 2px solid rgba(82, 255, 168, 0.4);
            }}
        """)
        
        # Make card clickable to select radio button
        pin_frame.mousePressEvent = lambda e: self.pin_radio.setChecked(True)
        pin_layout = QVBoxLayout(pin_frame)
        pin_layout.setContentsMargins(24, 20, 24, 20)
        pin_layout.setSpacing(8)
        
        self.pin_radio = QRadioButton("🔢 PIN Code")
        self.pin_radio.setFont(QFont("Arial", 14, QFont.Bold))
        self.pin_radio.setStyleSheet(f"""
            QRadioButton {{
                color: {TEXT_COLOR};
                background: transparent;
                spacing: 10px;
            }}
            QRadioButton::indicator {{
                width: 20px;
                height: 20px;
                border-radius: 10px;
                border: 2px solid rgba(82, 255, 168, 0.4);
                background: rgba(30, 30, 30, 0.9);
            }}
            QRadioButton::indicator:checked {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:1,
                           stop:0 {BUTTON_COLOR}, stop:1 rgba(82, 255, 168, 0.8));
                border: 2px solid {BUTTON_COLOR};
            }}
            QRadioButton::indicator:hover {{
                border: 2px solid rgba(82, 255, 168, 0.6);
            }}
        """)
        self.pin_radio.setChecked(True)
        pin_layout.addWidget(self.pin_radio)
        
        pin_desc_label = QLabel("Quick and easy 4-6 digit code")
        pin_desc_label.setFont(QFont("Arial", 11))
        pin_desc_label.setStyleSheet(f"color: {TEXT_COLOR}; opacity: 0.7; background: transparent; padding-left: 24px;")
        pin_layout.addWidget(pin_desc_label)
        
        layout.addWidget(pin_frame)
        
        # Password option card
        password_frame = QWidget()
        password_frame.setObjectName("SecurityCard")
        password_frame.setCursor(Qt.PointingHandCursor)
        password_frame.setStyleSheet(f"""
            QWidget#SecurityCard {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(28, 28, 28, 0.9), stop:1 rgba(21, 21, 21, 0.85));
                border: 2px solid rgba(82, 255, 168, 0.2);
                border-radius: 16px;
            }}
            QWidget#SecurityCard:hover {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(34, 34, 34, 0.95), stop:1 rgba(26, 26, 26, 0.9));
                border: 2px solid rgba(82, 255, 168, 0.4);
            }}
        """)
        
        # Make card clickable to select radio button
        password_frame.mousePressEvent = lambda e: self.password_radio.setChecked(True)
        password_layout = QVBoxLayout(password_frame)
        password_layout.setContentsMargins(24, 20, 24, 20)
        password_layout.setSpacing(8)
        
        self.password_radio = QRadioButton("🔑 Password")
        self.password_radio.setFont(QFont("Arial", 14, QFont.Bold))
        self.password_radio.setStyleSheet(f"""
            QRadioButton {{
                color: {TEXT_COLOR};
                background: transparent;
                spacing: 10px;
            }}
            QRadioButton::indicator {{
                width: 20px;
                height: 20px;
                border-radius: 10px;
                border: 2px solid rgba(82, 255, 168, 0.4);
                background: rgba(30, 30, 30, 0.9);
            }}
            QRadioButton::indicator:checked {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:1,
                           stop:0 {BUTTON_COLOR}, stop:1 rgba(82, 255, 168, 0.8));
                border: 2px solid {BUTTON_COLOR};
            }}
            QRadioButton::indicator:hover {{
                border: 2px solid rgba(82, 255, 168, 0.6);
            }}
        """)
        password_layout.addWidget(self.password_radio)
        
        # Group radio buttons so only one can be selected
        self.security_method_group = QButtonGroup(widget)
        self.security_method_group.addButton(self.pin_radio)
        self.security_method_group.addButton(self.password_radio)
        
        password_desc_label = QLabel("Stronger alphanumeric code (8+ characters)")
        password_desc_label.setFont(QFont("Arial", 11))
        password_desc_label.setStyleSheet(f"color: {TEXT_COLOR}; opacity: 0.7; background: transparent; padding-left: 24px;")
        password_layout.addWidget(password_desc_label)
        
        layout.addWidget(password_frame)
        
        layout.addStretch()
        
        # Buttons
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(14)
        
        next_button = QPushButton("➜ Next")
        next_button.setFixedHeight(50)
        next_button.setFixedWidth(140)
        next_button.setCursor(Qt.PointingHandCursor)
        next_button.setStyleSheet(f"""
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
        next_button.clicked.connect(self.on_security_method_next)
        
        buttons_layout.addStretch()
        buttons_layout.addWidget(next_button)
        
        layout.addLayout(buttons_layout)
        
        return widget
    
    def _create_pin_step(self):
        """Create the PIN setup step."""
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
        
        # Title
        title_label = QLabel("🔢 Setup PIN")
        title_label.setFont(QFont("Arial", 24, QFont.Bold))
        title_label.setStyleSheet(f"color: {TEXT_COLOR}; background: transparent;")
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        subtitle_label = QLabel("Enter a 4-6 digit PIN code")
        subtitle_label.setFont(QFont("Arial", 12))
        subtitle_label.setStyleSheet(f"color: {TEXT_COLOR}; opacity: 0.75; background: transparent;")
        subtitle_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle_label)
        
        layout.addSpacing(28)
        
        # PIN input
        pin_label = QLabel("PIN")
        pin_label.setFont(QFont("Arial", 12, QFont.Bold))
        pin_label.setStyleSheet(f"color: {TEXT_COLOR}; background: transparent;")
        layout.addWidget(pin_label)
        
        self.pin_input = QLineEdit()
        self.pin_input.setPlaceholderText("Enter PIN")
        self.pin_input.setEchoMode(QLineEdit.Password)
        self.pin_input.setFixedHeight(48)
        self.pin_input.setStyleSheet(f"""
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
        layout.addWidget(self.pin_input)
        
        # Confirm PIN input
        confirm_label = QLabel("Confirm PIN")
        confirm_label.setFont(QFont("Arial", 12, QFont.Bold))
        confirm_label.setStyleSheet(f"color: {TEXT_COLOR}; background: transparent;")
        layout.addWidget(confirm_label)
        
        self.pin_confirm_input = QLineEdit()
        self.pin_confirm_input.setPlaceholderText("Confirm PIN")
        self.pin_confirm_input.setEchoMode(QLineEdit.Password)
        self.pin_confirm_input.setFixedHeight(48)
        self.pin_confirm_input.setStyleSheet(f"""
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
        layout.addWidget(self.pin_confirm_input)
        
        # Message label
        self.pin_message_label = QLabel("")
        self.pin_message_label.setFont(QFont("Arial", 12, QFont.Bold))
        self.pin_message_label.setStyleSheet("color: #FF6B6B; font-weight: bold; background: transparent;")
        self.pin_message_label.setAlignment(Qt.AlignCenter)
        self.pin_message_label.setWordWrap(True)
        layout.addWidget(self.pin_message_label)
        
        layout.addStretch()
        
        # Buttons
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(14)
        
        back_button = QPushButton("← Back")
        back_button.setFixedHeight(50)
        back_button.setFixedWidth(120)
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
        back_button.clicked.connect(self.go_back)
        
        next_button = QPushButton("➜ Next")
        next_button.setFixedHeight(50)
        next_button.setFixedWidth(140)
        next_button.setCursor(Qt.PointingHandCursor)
        next_button.setStyleSheet(f"""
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
        next_button.clicked.connect(self.on_pin_next)
        
        buttons_layout.addWidget(back_button)
        buttons_layout.addStretch()
        buttons_layout.addWidget(next_button)
        
        layout.addLayout(buttons_layout)
        
        return widget
    
    def _create_password_step(self):
        """Create the password setup step."""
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
        
        # Title
        title_label = QLabel("🔑 Setup Password")
        title_label.setFont(QFont("Arial", 24, QFont.Bold))
        title_label.setStyleSheet(f"color: {TEXT_COLOR}; background: transparent;")
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        subtitle_label = QLabel("Enter your password (at least 8 characters)")
        subtitle_label.setFont(QFont("Arial", 12))
        subtitle_label.setStyleSheet(f"color: {TEXT_COLOR}; opacity: 0.75; background: transparent;")
        subtitle_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle_label)
        
        layout.addSpacing(28)
        
        # Password input
        password_label = QLabel("Password")
        password_label.setFont(QFont("Arial", 12, QFont.Bold))
        password_label.setStyleSheet(f"color: {TEXT_COLOR}; background: transparent;")
        layout.addWidget(password_label)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter Password")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setFixedHeight(48)
        self.password_input.setStyleSheet(f"""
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
        layout.addWidget(self.password_input)
        
        # Confirm password input
        confirm_label = QLabel("Confirm Password")
        confirm_label.setFont(QFont("Arial", 12, QFont.Bold))
        confirm_label.setStyleSheet(f"color: {TEXT_COLOR}; background: transparent;")
        layout.addWidget(confirm_label)
        
        self.password_confirm_input = QLineEdit()
        self.password_confirm_input.setPlaceholderText("Confirm Password")
        self.password_confirm_input.setEchoMode(QLineEdit.Password)
        self.password_confirm_input.setFixedHeight(48)
        self.password_confirm_input.setStyleSheet(f"""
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
        layout.addWidget(self.password_confirm_input)
        
        # Message label
        self.password_message_label = QLabel("")
        self.password_message_label.setFont(QFont("Arial", 12, QFont.Bold))
        self.password_message_label.setStyleSheet("color: #FF6B6B; font-weight: bold; background: transparent;")
        self.password_message_label.setAlignment(Qt.AlignCenter)
        self.password_message_label.setWordWrap(True)
        layout.addWidget(self.password_message_label)
        
        layout.addStretch()
        
        # Buttons
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(14)
        
        back_button = QPushButton("← Back")
        back_button.setFixedHeight(50)
        back_button.setFixedWidth(120)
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
        back_button.clicked.connect(self.go_back)
        
        next_button = QPushButton("➜ Next")
        next_button.setFixedHeight(50)
        next_button.setFixedWidth(140)
        next_button.setCursor(Qt.PointingHandCursor)
        next_button.setStyleSheet(f"""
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
        next_button.clicked.connect(self.on_password_next)
        
        buttons_layout.addWidget(back_button)
        buttons_layout.addStretch()
        buttons_layout.addWidget(next_button)
        
        layout.addLayout(buttons_layout)
        
        return widget
    
    def _create_passphrase_step(self):
        """Create the passphrase display step."""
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
        title_label = QLabel("🔐 Your Encryption Passphrase")
        title_label.setFont(QFont("Arial", 24, QFont.Bold))
        title_label.setStyleSheet(f"color: {BUTTON_COLOR}; background: transparent; border: none;")
        title_label.setAlignment(Qt.AlignCenter)
        header_layout.addWidget(title_label)
        
        # Subtitle
        subtitle_label = QLabel("Save this passphrase securely. You can use it to recover your account on any device.")
        subtitle_label.setFont(QFont("Arial", 12))
        subtitle_label.setStyleSheet(f"color: {TEXT_COLOR}; opacity: 0.75; background: transparent; border: none;")
        subtitle_label.setAlignment(Qt.AlignCenter)
        subtitle_label.setWordWrap(True)
        header_layout.addWidget(subtitle_label)
        
        layout.addWidget(header_frame)
        
        layout.addSpacing(10)
        
        # Warning label (no frame)
        warning_label = QLabel("⚠️ IMPORTANT: Write this down in a safe place. If you lose this, you cannot recover your files.")
        warning_label.setFont(QFont("Arial", 11, QFont.Bold))
        warning_label.setStyleSheet("color: #FFB84D; background: transparent; border: none;")
        warning_label.setAlignment(Qt.AlignCenter)
        warning_label.setWordWrap(True)
        layout.addWidget(warning_label)
        
        layout.addSpacing(20)
        
        # Passphrase display box
        self.passphrase_display = QTextEdit()
        self.passphrase_display.setReadOnly(True)
        self.passphrase_display.setFixedHeight(90)
        self.passphrase_display.setStyleSheet(f"""
            QTextEdit {{
                color: {BUTTON_COLOR};
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(26, 26, 26, 0.9), stop:1 rgba(20, 20, 20, 0.85));
                border: 2px solid rgba(82, 255, 168, 0.3);
                border-radius: 14px;
                padding: 14px;
                font-family: 'Courier New', monospace;
                font-size: 12px;
                font-weight: bold;
                letter-spacing: 0.5px;
            }}
        """)
        layout.addWidget(self.passphrase_display)
        
        # Copy button
        copy_button = QPushButton("📋 Copy to Clipboard")
        copy_button.setFixedHeight(50)
        copy_button.setCursor(Qt.PointingHandCursor)
        copy_button.setStyleSheet(f"""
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
        copy_button.clicked.connect(self.copy_passphrase)
        layout.addWidget(copy_button)
        
        # Message label for copy feedback
        self.passphrase_copy_message = QLabel("")
        self.passphrase_copy_message.setFont(QFont("Arial", 12, QFont.Bold))
        self.passphrase_copy_message.setStyleSheet("color: #51CF66; font-weight: bold; background: transparent;")
        self.passphrase_copy_message.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.passphrase_copy_message)
        
        layout.addStretch()
        
        # Confirmation checkbox
        self.passphrase_checkbox = QCheckBox("✓ I have saved my passphrase in a secure location")
        self.passphrase_checkbox.setFont(QFont("Arial", 12, QFont.Bold))
        self.passphrase_checkbox.setStyleSheet(f"""
            QCheckBox {{
                color: {TEXT_COLOR};
                background: transparent;
                spacing: 10px;
            }}
            QCheckBox::indicator {{
                width: 22px;
                height: 22px;
                border-radius: 6px;
                border: 2px solid rgba(82, 255, 168, 0.4);
                background: rgba(30, 30, 30, 0.9);
            }}
            QCheckBox::indicator:checked {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:1,
                           stop:0 {BUTTON_COLOR}, stop:1 rgba(82, 255, 168, 0.8));
                border: 2px solid {BUTTON_COLOR};
            }}
            QCheckBox::indicator:hover {{
                border: 2px solid rgba(82, 255, 168, 0.6);
            }}
        """)
        self.passphrase_checkbox.stateChanged.connect(self.on_checkbox_changed)
        layout.addWidget(self.passphrase_checkbox)
        
        layout.addSpacing(10)
        
        # Finish button (initially disabled)
        self.finish_button = QPushButton("✓ Finish Setup")
        self.finish_button.setFixedHeight(50)
        self.finish_button.setCursor(Qt.PointingHandCursor)
        self.finish_button.setEnabled(False)
        self.finish_button.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(82, 255, 168, 0.3), stop:1 rgba(82, 255, 168, 0.2));
                color: rgba(255, 255, 255, 0.4);
                border-radius: 12px;
                font-weight: bold;
                font-size: 15px;
                border: 1px solid rgba(82, 255, 168, 0.2);
                letter-spacing: 0.5px;
            }}
            QPushButton:enabled {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 {BUTTON_COLOR}, stop:1 rgba(82, 255, 168, 0.85));
                color: #000000;
                border: 1px solid rgba(255,255,255,0.15);
            }}
            QPushButton:enabled:hover {{
                background: {BUTTON_HOVER_COLOR};
            }}
        """)
        self.finish_button.clicked.connect(self.complete_signup)
        layout.addWidget(self.finish_button)
        
        return widget
    
    def on_security_method_next(self):
        """Handle security method selection."""
        if self.pin_radio.isChecked():
            self.security_method = "pin"
            self.setCurrentIndex(self.STEP_PIN)
        elif self.password_radio.isChecked():
            self.security_method = "password"
            self.setCurrentIndex(self.STEP_PASSWORD)
    
    def on_pin_next(self):
        """Handle PIN setup completion."""
        pin = self.pin_input.text()
        pin_confirm = self.pin_confirm_input.text()
        
        if not pin:
            self.pin_message_label.setText("PIN cannot be empty!")
            return
        
        if len(pin) < 4 or len(pin) > 6:
            self.pin_message_label.setText("PIN must be 4-6 digits!")
            return
        
        if not pin.isdigit():
            self.pin_message_label.setText("PIN must contain only digits!")
            return
        
        if pin != pin_confirm:
            self.pin_message_label.setText("PINs do not match!")
            return
        
        self.credential = pin
        self._show_passphrase()
    
    def on_password_next(self):
        """Handle password setup completion."""
        password = self.password_input.text()
        password_confirm = self.password_confirm_input.text()
        
        if not password:
            self.password_message_label.setText("Password cannot be empty!")
            return
        
        if len(password) < 8:
            self.password_message_label.setText("Password must be at least 8 characters!")
            return
        
        if password != password_confirm:
            self.password_message_label.setText("Passwords do not match!")
            return
        
        self.credential = password
        self._show_passphrase()
    
    def _show_passphrase(self):
        """Create user and show the passphrase."""
        # Create user - this generates the passphrase
        result = UserConfig.create_user(self.security_method, self.credential)
        
        if result:
            self.passphrase = result['passphrase']
            self.passphrase_display.setText(self.passphrase)
            
            # Log successful account creation
            AuthLogger.log_attempt(
                UserConfig.get_username(),
                self.security_method,
                True,
                details=f"New account created with {self.security_method} authentication"
            )
            
            # Show passphrase step
            self.setCurrentIndex(self.STEP_PASSPHRASE)
        else:
            # Log failed account creation attempt
            AuthLogger.log_attempt(
                UserConfig.get_username(),
                self.security_method,
                False,
                details="Failed to create account - user may already exist"
            )
            
            # Show error message based on current step
            if self.security_method == "pin":
                self.pin_message_label.setText("Failed to create account. User may already exist.")
            else:
                self.password_message_label.setText("Failed to create account. User may already exist.")
    
    def on_checkbox_changed(self, state):
        """Enable/disable finish button based on checkbox state."""
        from PyQt5.QtCore import Qt
        self.finish_button.setEnabled(state == Qt.Checked)
    
    def copy_passphrase(self):
        """Copy passphrase to clipboard."""
        from PyQt5.QtWidgets import QApplication
        clipboard = QApplication.clipboard()
        clipboard.setText(self.passphrase)
        self.passphrase_copy_message.setText("✓ Passphrase copied to clipboard!")
        
        # Clear message after 3 seconds
        from PyQt5.QtCore import QTimer
        QTimer.singleShot(3000, lambda: self.passphrase_copy_message.setText(""))
    
    def complete_signup(self):
        """Complete the signup process and proceed to home screen."""
        # Switch to home screen
        if self.parent_app:
            self.parent_app.on_signup_complete(self.passphrase)
    
    def go_back(self):
        """Go back to security method selection step."""
        # Always return to the first step (security method selection)
        # when back button is clicked from PIN or Password step
        self.setCurrentIndex(self.STEP_SECURITY_METHOD)
        # Clear message labels when going back
        self.pin_message_label.setText("")
        self.password_message_label.setText("")
    
    def clear_all(self):
        """Clear all fields and reset to security method step."""
        self.pin_input.clear()
        self.pin_confirm_input.clear()
        self.password_input.clear()
        self.password_confirm_input.clear()
        self.pin_message_label.setText("")
        self.password_message_label.setText("")
        self.pin_radio.setChecked(True)
        
        # Clear passphrase step fields
        if hasattr(self, 'passphrase_display'):
            self.passphrase_display.clear()
        if hasattr(self, 'passphrase_copy_message'):
            self.passphrase_copy_message.setText("")
        if hasattr(self, 'passphrase_checkbox'):
            self.passphrase_checkbox.setChecked(False)
        if hasattr(self, 'finish_button'):
            self.finish_button.setEnabled(False)
        
        # Reset credentials
        self.security_method = None
        self.credential = None
        self.passphrase = None
        
        # Always reset to the first step
        self.setCurrentIndex(self.STEP_SECURITY_METHOD)
