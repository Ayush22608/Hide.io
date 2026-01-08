"""
Home screen - Main container with sidebar navigation and modular pages
"""
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout,
    QFrame, QStackedWidget
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from utils.constants import (
    BACKGROUND_COLOR, TEXT_COLOR, BUTTON_COLOR, BUTTON_HOVER_COLOR,
    BORDER_COLOR, BUTTON_RADIUS
)
from utils.file_encryption import FileEncryption
from screens.vault_page import VaultPage
from screens.backup_page import BackupPage
from screens.activity_page import ActivityPage
from screens.settings_page import SettingsPage


class HomeScreen(QWidget):
    """Home screen with sidebar navigation and modular pages."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_app = parent
        self.passphrase = None
        self.file_encryption = None
        self.current_page_index = 0
        
        self.setWindowTitle("Hide.io - Vault")
        self.setStyleSheet(f"background-color: {BACKGROUND_COLOR};")

        # Store nav buttons for highlighting (initialize before creating sidebar)
        self.nav_buttons = []

        # Main layout
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Left sidebar
        self.sidebar = self._create_sidebar()
        main_layout.addWidget(self.sidebar)
        
        # Right content area with pages
        self.content_stack = QStackedWidget()
        self.content_stack.setStyleSheet(f"background-color: {BACKGROUND_COLOR};")
        
        # Create modular pages
        self.vault_page = VaultPage(self)
        self.backup_page = BackupPage(self)
        self.activity_page = ActivityPage(self)
        self.settings_page = SettingsPage(self)
        
        self.content_stack.addWidget(self.vault_page)
        self.content_stack.addWidget(self.backup_page)
        self.content_stack.addWidget(self.activity_page)
        self.content_stack.addWidget(self.settings_page)
        
        main_layout.addWidget(self.content_stack, 1)
    
    def _create_sidebar(self):
        """Create left sidebar with navigation (professional redesign)."""
        sidebar = QFrame()
        sidebar.setFixedWidth(240)
        sidebar.setObjectName("SidebarFrame")
        # Modern gradient with subtle glow
        sidebar.setStyleSheet(f"""
            QFrame#SidebarFrame {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(26, 26, 26, 0.98), stop:0.5 rgba(20, 20, 20, 0.95), stop:1 rgba(15, 15, 15, 0.98));
                border-right: 2px solid rgba(82, 255, 168, 0.2);
            }}
        """)
        
        # Add subtle shadow effect to sidebar
        try:
            from PyQt5.QtWidgets import QGraphicsDropShadowEffect
            from PyQt5.QtGui import QColor
            shadow = QGraphicsDropShadowEffect()
            shadow.setBlurRadius(30)
            shadow.setColor(QColor(0, 0, 0, 150))
            shadow.setOffset(4, 0)
            sidebar.setGraphicsEffect(shadow)
        except:
            pass
        
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(18, 28, 18, 24)
        layout.setSpacing(8)
        
        # App title with brand badge
        title_frame = QFrame()
        title_frame.setStyleSheet("""
            QFrame {
                background: transparent;
                border: none;
            }
        """)
        
        title_layout = QHBoxLayout(title_frame)
        title_layout.setContentsMargins(8, 12, 8, 12)
        title_layout.setSpacing(10)
        title_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        
        lock_icon = QLabel("🔒")
        lock_icon.setFont(QFont("Segoe UI Emoji", 18))
        lock_icon.setStyleSheet("background: transparent; border: none;")
        lock_icon.setAlignment(Qt.AlignCenter)
        title_layout.addWidget(lock_icon)
        
        title_label = QLabel("Hide.io")
        title_label.setFont(QFont("Arial", 22, QFont.Bold))
        title_label.setStyleSheet(f"color: {BUTTON_COLOR}; letter-spacing: 1px; background: transparent; border: none;")
        title_layout.addWidget(title_label)
        
        title_layout.addStretch()
        
        layout.addWidget(title_frame)
        
        layout.addSpacing(32)
        
        # Navigation buttons
        nav_items = [
            ("🏠 Vault", 0),
            ("📥 Backup", 1),
            ("📊 Activity", 2),
            ("⚙️ Settings", 3)
        ]
        
        for label, index in nav_items:
            btn = QPushButton(label)
            btn.setFixedHeight(50)
            btn.setProperty("nav_index", index)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setStyleSheet(self._get_nav_button_style(False))
            btn.clicked.connect(lambda checked, i=index: self.switch_page(i))
            layout.addWidget(btn)
            self.nav_buttons.append(btn)
            layout.addSpacing(6)
        
        layout.addStretch()
        
        # Logout button
        logout_btn = QPushButton("🚪 Logout")
        logout_btn.setFixedHeight(44)
        logout_btn.setCursor(Qt.PointingHandCursor)
        logout_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(85, 31, 31, 0.9), stop:1 rgba(70, 25, 25, 0.85));
                color: {TEXT_COLOR};
                border-radius: 12px;
                font-weight: bold;
                font-size: 13px;
                border: 1px solid rgba(109, 42, 42, 0.6);
                letter-spacing: 0.4px;
            }}
            QPushButton:hover {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(122, 43, 43, 0.95), stop:1 rgba(100, 35, 35, 0.9));
                border: 1px solid rgba(109, 42, 42, 0.8);
            }}
        """)
        logout_btn.clicked.connect(self.logout)
        layout.addWidget(logout_btn)
        
        return sidebar
    
    def _get_nav_button_style(self, is_active):
        """Return premium nav button style with left accent bar."""
        if is_active:
            return f"""
                QPushButton {{
                    font-size: 14px;
                    font-weight: bold;
                    text-align: left;
                    padding: 0 18px 0 20px;
                    border-radius: 12px;
                    background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                                 stop:0 {BUTTON_COLOR}, stop:1 rgba(82, 255, 168, 0.85));
                    color: #000000;
                    border-left: 4px solid rgba(82, 255, 168, 1);
                    border-top: 1px solid rgba(255,255,255,0.15);
                    border-right: 1px solid rgba(255,255,255,0.1);
                    border-bottom: 1px solid rgba(0,0,0,0.25);
                    letter-spacing: 0.3px;
                }}
                QPushButton:hover {{
                    background: {BUTTON_HOVER_COLOR};
                }}
            """
        else:
            return f"""
                QPushButton {{
                    font-size: 14px;
                    font-weight: 600;
                    text-align: left;
                    padding: 0 18px 0 20px;
                    border-radius: 12px;
                    background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                               stop:0 rgba(82, 255, 168, 0.02), stop:1 rgba(82, 255, 168, 0.01));
                    color: {TEXT_COLOR};
                    border-left: 4px solid transparent;
                    border-top: 1px solid rgba(82, 255, 168, 0.08);
                    border-right: 1px solid rgba(82, 255, 168, 0.08);
                    border-bottom: 1px solid rgba(82, 255, 168, 0.08);
                    letter-spacing: 0.3px;
                }}
                QPushButton:hover {{
                    background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                               stop:0 rgba(82, 255, 168, 0.12), stop:1 rgba(82, 255, 168, 0.08));
                    border-left: 4px solid rgba(82, 255, 168, 0.5);
                    border-top: 1px solid rgba(82, 255, 168, 0.2);
                    border-right: 1px solid rgba(82, 255, 168, 0.15);
                    border-bottom: 1px solid rgba(82, 255, 168, 0.2);
                }}
            """
    
    def switch_page(self, index):
        """Switch to a different page and update nav highlighting."""
        self.current_page_index = index
        self.content_stack.setCurrentIndex(index)
        
        # Update button styles
        for i, btn in enumerate(self.nav_buttons):
            btn.setStyleSheet(self._get_nav_button_style(i == index))
        
        # Refresh pages when opened
        if index == 1:  # Backup page
            self.backup_page.refresh_backup_info()
        elif index == 2:  # Activity page
            self.activity_page.refresh_activity()
        elif index == 3:  # Settings page
            self.settings_page.refresh_user_info()
    
    def refresh(self, passphrase=None):
        """Refresh vault display with passphrase."""
        if passphrase:
            self.passphrase = passphrase
            self.file_encryption = FileEncryption(passphrase)
        
        if not self.file_encryption:
            return
        
        # Pass encryption to vault page
        self.vault_page.set_file_encryption(self.file_encryption)
        
        # Pass passphrase to backup page
        self.backup_page.set_passphrase(self.passphrase)
        
        # Highlight first page
        self.switch_page(0)
    
    def logout(self):
        """Handle logout."""
        if self.parent_app:
            self.parent_app.logout()
