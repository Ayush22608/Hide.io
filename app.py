from PyQt5.QtWidgets import QApplication, QStackedWidget
import sys
from screens.signup_screen import SignupScreen
from screens.auth_screen import AuthenticationScreen
from screens.home_screen import HomeScreen
from utils.user_config import UserConfig


class MainApp(QStackedWidget):
    """Main application class managing screen navigation."""
    
    # Screen indices
    SIGNUP_SCREEN_INDEX = 0
    AUTH_SCREEN_INDEX = 1
    HOME_SCREEN_INDEX = 2
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Hide.io - Secure Storage")
        self.setMinimumSize(1100, 750)
        self.resize(1280, 820)
        self.setStyleSheet("background-color: #0a0a0a;")
        
        # Store user passphrase (kept in memory during session)
        self.user_passphrase = None

        # Initialize screens
        self.signup_screen = SignupScreen(self)
        self.auth_screen = AuthenticationScreen(self)
        self.home_screen = HomeScreen(self)

        # Add screens to stacked widget
        self.addWidget(self.signup_screen)      # Index 0
        self.addWidget(self.auth_screen)        # Index 1
        self.addWidget(self.home_screen)        # Index 2

        # Determine which screen to show first
        self._show_initial_screen()
    
    def _show_initial_screen(self):
        """Show signup or authentication screen based on whether user exists."""
        if UserConfig.user_exists():
            # User already registered, show authentication screen
            self.auth_screen.clear_all()
            self.setCurrentIndex(self.AUTH_SCREEN_INDEX)
        else:
            # No user registered, show signup screen
            self.signup_screen.clear_all()
            self.setCurrentIndex(self.SIGNUP_SCREEN_INDEX)
    
    def on_signup_complete(self, passphrase=None):
        """Called when signup is complete."""
        if passphrase:
            self.user_passphrase = passphrase
        
        # Update last login
        UserConfig.update_last_login()
        self.show_home_screen()
    
    def on_auth_complete(self, passphrase=None):
        """Called when authentication is complete."""
        if passphrase:
            self.user_passphrase = passphrase
        
        # Update last login
        UserConfig.update_last_login()
        self.show_home_screen()
    
    def show_home_screen(self):
        """Show the home screen."""
        self.home_screen.refresh(self.user_passphrase)
        self.setCurrentIndex(self.HOME_SCREEN_INDEX)
    
    def logout(self):
        """Log out and return to authentication screen."""
        self.auth_screen.clear_all()
        self.auth_screen.refresh_screen()
        self.setCurrentIndex(self.AUTH_SCREEN_INDEX)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    main_app = MainApp()
    main_app.show()
    sys.exit(app.exec_())