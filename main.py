"""
Hide.io - Secure Storage Application
Entry point for the application
"""
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QIcon
import sys
from app import MainApp


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon("icon.png"))
    main_app = MainApp()
    main_app.show()
    sys.exit(app.exec_())