from PyQt5.QtWidgets import QFrame, QRadioButton, QLabel, QVBoxLayout, QHBoxLayout, QButtonGroup
from PyQt5.QtGui import QFont

class OptionCard(QFrame):
    """Custom card containing a radio button, icon, title, and subtitle."""
    def __init__(self, title, subtitle, icon, group, parent=None):
        super().__init__(parent)
        self.setObjectName(title)
        self.setStyleSheet("""
            QFrame {
                background-color: #000000;
                border: 1px solid #888888;
                border-radius: 10px;
            }
            QRadioButton {
                spacing: 8px;
                color: white;
            }
        """)
        self.setFixedHeight(70)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 10, 15, 10)
        layout.setSpacing(10)

        # Radio button
        self.radio = QRadioButton()
        group.addButton(self.radio)
        layout.addWidget(self.radio, alignment=Qt.AlignTop)

        # Icon label
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Arial", 18))
        icon_label.setStyleSheet("color: white;")
        layout.addWidget(icon_label, alignment=Qt.AlignTop)

        # Title and subtitle
        text_box = QVBoxLayout()
        title_label = QLabel(title)
        title_label.setStyleSheet("color: white; font-weight: bold; font-size: 14px;")
        subtitle_label = QLabel(subtitle)
        subtitle_label.setStyleSheet("color: white; font-size: 12px; opacity: 0.7;")
        text_box.addWidget(title_label)
        text_box.addWidget(subtitle_label)
        layout.addLayout(text_box)

        layout.addStretch()