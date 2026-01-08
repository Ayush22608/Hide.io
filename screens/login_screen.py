from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QVBoxLayout, QPushButton, QHBoxLayout
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from utils.user_config import UserConfig
from utils.constants import (
    BACKGROUND_COLOR, TEXT_COLOR, BUTTON_COLOR, BUTTON_HOVER_COLOR,
    BORDER_COLOR, TITLE_FONT, BUTTON_RADIUS
)


class LoginScreen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_app = parent
        self.setWindowTitle("Login")
        self.setStyleSheet(f"background-color: {BACKGROUND_COLOR};")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(50, 50, 50, 50)
        layout.setSpacing(24)

        # Premium header frame with brand badge
        header_frame = QWidget()
        header_frame.setStyleSheet(f"""
            QWidget {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                           stop:0 rgba(82, 255, 168, 0.15), stop:1 rgba(82, 255, 168, 0.08));
                border-radius: 16px;
                border: 1px solid rgba(82, 255, 168, 0.25);
            }}
        """)
        
        # Add shadow to header
        try:
            from PyQt5.QtWidgets import QGraphicsDropShadowEffect
            from PyQt5.QtGui import QColor
            header_shadow = QGraphicsDropShadowEffect()
            header_shadow.setBlurRadius(20)
            header_shadow.setColor(QColor(0, 0, 0, 100))
            header_shadow.setOffset(0, 4)
            header_frame.setGraphicsEffect(header_shadow)
        except:
            pass
        
        header_layout = QVBoxLayout(header_frame)
        header_layout.setContentsMargins(28, 24, 28, 24)
        header_layout.setSpacing(12)
        
        # Title with lock icon
        title_layout = QHBoxLayout()
        title_layout.setSpacing(12)
        title_layout.setAlignment(Qt.AlignCenter)
        
        lock_label = QLabel("🔒")
        lock_label.setFont(QFont("Arial", 36))
        lock_label.setStyleSheet("background: transparent;")
        title_layout.addWidget(lock_label)
        
        title_label = QLabel("Hide.io")
        title_label.setFont(QFont("Arial", 32, QFont.Bold))
        title_label.setStyleSheet(f"color: {BUTTON_COLOR}; letter-spacing: 1.2px; background: transparent;")
        title_layout.addWidget(title_label)
        
        header_layout.addLayout(title_layout)

        subtitle_label = QLabel("Your files are encrypted and protected")
        subtitle_label.setFont(QFont("Arial", 12))
        subtitle_label.setStyleSheet(f"color: {TEXT_COLOR}; opacity: 0.75; background: transparent;")
        subtitle_label.setAlignment(Qt.AlignCenter)
        header_layout.addWidget(subtitle_label)
        
        layout.addWidget(header_frame)
        
        layout.addSpacing(28)

        username_label = QLabel("Username")
        username_label.setFont(QFont("Arial", 12, QFont.Bold))
        username_label.setStyleSheet(f"color: {TEXT_COLOR}; background: transparent;")
        layout.addWidget(username_label)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter your username")
        self.username_input.setFixedHeight(48)
        self.username_input.setStyleSheet(f"""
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
        layout.addWidget(self.username_input)

        password_label = QLabel("Password")
        password_label.setFont(QFont("Arial", 12, QFont.Bold))
        password_label.setStyleSheet(f"color: {TEXT_COLOR}; background: transparent;")
        layout.addWidget(password_label)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter your password")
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

        # Buttons layout
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(14)

        login_button = QPushButton("🔓 Login")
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
        login_button.clicked.connect(self.handle_login)
        buttons_layout.addWidget(login_button)

        signup_button = QPushButton("✨ Sign Up")
        signup_button.setFixedHeight(50)
        signup_button.setCursor(Qt.PointingHandCursor)
        signup_button.setStyleSheet(f"""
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
        signup_button.clicked.connect(self.go_to_signup)
        buttons_layout.addWidget(signup_button)

        layout.addLayout(buttons_layout)

        self.message_label = QLabel("")
        self.message_label.setFont(QFont("Arial", 12, QFont.Bold))
        self.message_label.setStyleSheet("color: #FF6B6B; font-weight: bold; background: transparent;")
        self.message_label.setAlignment(Qt.AlignCenter)
        self.message_label.setWordWrap(True)
        layout.addWidget(self.message_label)
        
        layout.addStretch()

    def handle_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text()
        
        if not username or not password:
            self.message_label.setText("Please enter both username and password.")
            return
        
        # Verify credentials using UserConfig
        if UserConfig.verify_user(username, password):
            self.message_label.setStyleSheet("color: #51CF66; font-weight: bold;")
            self.message_label.setText("Login successful!")
            
            # Switch to home screen
            if self.parent_app:
                self.parent_app.set_current_user(username)
                self.parent_app.show_home_screen()
        else:
            self.message_label.setStyleSheet("color: #FF6B6B; font-weight: bold;")
            self.message_label.setText("Invalid username or password.")

    def go_to_signup(self):
        """Switch to sign-up screen."""
        if self.parent_app:
            self.parent_app.show_signup_screen()

    def clear_fields(self):
        """Clear all input fields."""
        self.username_input.clear()
        self.password_input.clear()
        self.message_label.setText("")
        self.message_label.setStyleSheet("color: #FF6B6B; font-weight: bold;")