"""
Activity page - View recent file operations and authentication history
"""
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QScrollArea, QFrame, QHBoxLayout, 
    QPushButton, QButtonGroup
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from utils.constants import TEXT_COLOR, BORDER_COLOR, BUTTON_RADIUS, BUTTON_COLOR, BUTTON_HOVER_COLOR
from utils.auth_logger import AuthLogger
from datetime import datetime


class ActivityPage(QWidget):
    """Activity and history page displaying authentication logs."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_screen = parent
        self.current_filter = "all"  # all, success, failed
        self._create_ui()
    
    def _create_ui(self):
        """Create activity UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 35, 40, 35)
        layout.setSpacing(22)
        
        # Header block with premium styling (matching other pages)
        header_frame = QFrame()
        header_frame.setObjectName("ActivityHeader")
        header_frame.setStyleSheet(f"""
            QFrame#ActivityHeader {{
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
        
        title = QLabel("📊 Activity Log")
        title.setFont(QFont("Arial", 24, QFont.Bold))
        title.setStyleSheet(f"color: {TEXT_COLOR}; letter-spacing: 0.8px; background: transparent;")
        title_layout.addWidget(title)
        
        desc = QLabel("Authentication attempts and security events")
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
        refresh_btn.clicked.connect(self.refresh_activity)
        header_inner.addWidget(refresh_btn)
        
        layout.addWidget(header_frame)
        
        # Statistics section
        self.stats_frame = self._create_stats_section()
        layout.addWidget(self.stats_frame)
        
        # Filter buttons
        filter_layout = QHBoxLayout()
        filter_layout.setSpacing(10)
        
        filter_label = QLabel("Filter:")
        filter_label.setStyleSheet(f"color: {TEXT_COLOR}; font-weight: bold; background: transparent;")
        filter_layout.addWidget(filter_label)
        
        self.all_btn = QPushButton("All")
        self.success_btn = QPushButton("✓ Successful")
        self.failed_btn = QPushButton("✗ Failed")
        
        for btn in [self.all_btn, self.success_btn, self.failed_btn]:
            btn.setFixedHeight(38)
            btn.setCheckable(True)
        
        self.all_btn.setChecked(True)
        self.all_btn.clicked.connect(lambda: self.set_filter("all"))
        self.success_btn.clicked.connect(lambda: self.set_filter("success"))
        self.failed_btn.clicked.connect(lambda: self.set_filter("failed"))
        
        self._update_filter_button_styles()
        
        filter_layout.addWidget(self.all_btn)
        filter_layout.addWidget(self.success_btn)
        filter_layout.addWidget(self.failed_btn)
        filter_layout.addStretch()
        
        layout.addLayout(filter_layout)
        
        # Activity scroll area
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setStyleSheet(f"""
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
        
        self.activity_container = QWidget()
        self.activity_layout = QVBoxLayout(self.activity_container)
        self.activity_layout.setSpacing(14)
        self.activity_layout.setContentsMargins(0, 0, 0, 0)
        
        self.scroll.setWidget(self.activity_container)
        layout.addWidget(self.scroll)
        
        # Load initial activity
        self.refresh_activity()
    
    def _create_stats_section(self):
        """Create statistics section."""
        frame = QFrame()
        frame.setObjectName("StatsFrame")
        frame.setStyleSheet(f"""
            QFrame#StatsFrame {{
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
        layout.setContentsMargins(28, 18, 28, 18)
        layout.setSpacing(30)
        
        # Get statistics
        stats = AuthLogger.get_statistics()
        
        # Total attempts
        self.total_label = self._create_stat_widget("Total Attempts", str(stats['total_attempts']), "#FFFFFF")
        layout.addWidget(self.total_label, 1)
        
        # Successful attempts
        self.success_label = self._create_stat_widget("Successful", str(stats['successful_attempts']), "#51CF66")
        layout.addWidget(self.success_label, 1)
        
        # Failed attempts
        self.failed_label = self._create_stat_widget("Failed", str(stats['failed_attempts']), "#FF6B6B")
        layout.addWidget(self.failed_label, 1)
        
        # Success rate
        self.rate_label = self._create_stat_widget("Success Rate", f"{stats['success_rate']:.1f}%", "#FFD93D")
        layout.addWidget(self.rate_label, 1)
        
        return frame
    
    def _create_stat_widget(self, label_text, value_text, color):
        """Create a single stat widget."""
        widget = QFrame()
        widget.setStyleSheet("background: transparent; border: none;")
        layout = QVBoxLayout(widget)
        layout.setSpacing(4)
        layout.setContentsMargins(0, 0, 0, 0)
        
        value_label = QLabel(value_text)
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
    
    def _update_filter_button_styles(self):
        """Update filter button styles based on selection."""
        buttons = [
            (self.all_btn, "all"),
            (self.success_btn, "success"),
            (self.failed_btn, "failed")
        ]
        
        for btn, filter_type in buttons:
            btn.setCursor(Qt.PointingHandCursor)
            if btn.isChecked():
                btn.setStyleSheet(f"""
                    QPushButton {{
                        background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                                   stop:0 {BUTTON_COLOR}, stop:1 rgba(82, 255, 168, 0.85));
                        color: #000000;
                        border-radius: 10px;
                        padding: 8px 16px;
                        font-weight: bold;
                        font-size: 12px;
                        border: 1px solid rgba(255,255,255,0.15);
                    }}
                """)
            else:
                btn.setStyleSheet(f"""
                    QPushButton {{
                        background-color: #282828;
                        color: {TEXT_COLOR};
                        border-radius: 10px;
                        border: 1px solid rgba(82, 255, 168, 0.15);
                        padding: 8px 16px;
                        font-weight: bold;
                        font-size: 12px;
                    }}
                    QPushButton:hover {{
                        background-color: #353535;
                        border: 1px solid rgba(82, 255, 168, 0.3);
                    }}
                """)
    
    def set_filter(self, filter_type):
        """Set activity filter."""
        self.current_filter = filter_type
        
        # Update button states
        self.all_btn.setChecked(filter_type == "all")
        self.success_btn.setChecked(filter_type == "success")
        self.failed_btn.setChecked(filter_type == "failed")
        
        self._update_filter_button_styles()
        self.refresh_activity()
    
    def refresh_activity(self):
        """Refresh activity display."""
        # Clear existing entries
        while self.activity_layout.count():
            child = self.activity_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        # Update statistics
        stats = AuthLogger.get_statistics()
        self._update_stats_display(stats)
        
        # Get filtered logs
        success_filter = None
        if self.current_filter == "success":
            success_filter = True
        elif self.current_filter == "failed":
            success_filter = False
        
        logs = AuthLogger.get_logs(limit=100, success_only=success_filter)
        
        if not logs:
            no_activity = QLabel("No activity to display")
            no_activity.setFont(QFont("Arial", 14))
            no_activity.setStyleSheet(f"color: {TEXT_COLOR}; opacity: 0.5; background: transparent; padding: 40px;")
            no_activity.setAlignment(Qt.AlignCenter)
            self.activity_layout.addWidget(no_activity)
        else:
            for log in logs:
                entry_widget = self._create_activity_entry(log)
                self.activity_layout.addWidget(entry_widget)
        
        self.activity_layout.addStretch()
    
    def _update_stats_display(self, stats):
        """Update statistics display."""
        # Update each stat label
        total_value = self.total_label.findChild(QLabel)
        if total_value:
            for child in self.total_label.children():
                if isinstance(child, QLabel) and child.font().pointSize() == 22:
                    child.setText(str(stats['total_attempts']))
                    break
        
        success_value = self.success_label.findChild(QLabel)
        if success_value:
            for child in self.success_label.children():
                if isinstance(child, QLabel) and child.font().pointSize() == 22:
                    child.setText(str(stats['successful_attempts']))
                    break
        
        failed_value = self.failed_label.findChild(QLabel)
        if failed_value:
            for child in self.failed_label.children():
                if isinstance(child, QLabel) and child.font().pointSize() == 22:
                    child.setText(str(stats['failed_attempts']))
                    break
        
        rate_value = self.rate_label.findChild(QLabel)
        if rate_value:
            for child in self.rate_label.children():
                if isinstance(child, QLabel) and child.font().pointSize() == 22:
                    child.setText(f"{stats['success_rate']:.1f}%")
                    break
    
    def _create_activity_entry(self, log):
        """Create a single activity entry widget."""
        frame = QFrame()
        frame.setObjectName("ActivityEntry")
        success_color = '#51CF66' if log.get('success') else '#FF6B6B'
        frame.setStyleSheet(f"""
            QFrame#ActivityEntry {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                           stop:0 rgba(26, 26, 26, 0.7), stop:1 rgba(24, 24, 24, 0.65));
                border-left: 4px solid {success_color};
                border-top: 1px solid rgba(82, 255, 168, 0.15);
                border-right: 1px solid rgba(82, 255, 168, 0.15);
                border-bottom: 1px solid rgba(82, 255, 168, 0.15);
                border-radius: 14px;
            }}
            QFrame#ActivityEntry:hover {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                           stop:0 rgba(34, 34, 34, 0.95), stop:1 rgba(30, 30, 30, 0.9));
                border-top: 1px solid rgba(82, 255, 168, 0.3);
                border-right: 1px solid rgba(82, 255, 168, 0.3);
                border-bottom: 1px solid rgba(82, 255, 168, 0.3);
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
            frame.setGraphicsEffect(shadow)
        except:
            pass
        
        layout = QVBoxLayout(frame)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 16, 20, 16)
        
        # Header with icon and status
        header_layout = QHBoxLayout()
        
        icon = "✓" if log.get('success') else "✗"
        status_text = "Successful" if log.get('success') else "Failed"
        status_color = "#51CF66" if log.get('success') else "#FF6B6B"
        
        status_label = QLabel(f"{icon} {status_text}")
        status_label.setFont(QFont("Arial", 12, QFont.Bold))
        status_label.setStyleSheet(f"""
            color: {status_color};
            background-color: rgba({'81, 207, 102' if log.get('success') else '255, 107, 107'}, 0.15);
            padding: 5px 12px;
            border-radius: 8px;
        """)
        header_layout.addWidget(status_label)
        
        method_label = QLabel(f"{log.get('method', 'unknown').upper()}")
        method_label.setFont(QFont("Arial", 11, QFont.Bold))
        method_label.setStyleSheet(f"""
            color: #FFD93D;
            background-color: rgba(255, 217, 61, 0.15);
            padding: 5px 12px;
            border-radius: 8px;
        """)
        header_layout.addWidget(method_label)
        
        header_layout.addStretch()
        
        # Timestamp
        timestamp = log.get('timestamp', '')
        if timestamp:
            try:
                dt = datetime.fromisoformat(timestamp)
                time_str = dt.strftime("%Y-%m-%d %H:%M:%S")
            except:
                time_str = timestamp
        else:
            time_str = "Unknown time"
        
        time_label = QLabel(f"🕒 {time_str}")
        time_label.setFont(QFont("Arial", 10, QFont.Bold))
        time_label.setStyleSheet(f"""
            color: {TEXT_COLOR};
            opacity: 0.7;
            background-color: rgba(255,255,255,0.05);
            padding: 5px 12px;
            border-radius: 8px;
        """)
        header_layout.addWidget(time_label)
        
        layout.addLayout(header_layout)
        
        # Details
        details = log.get('details', 'No details available')
        details_label = QLabel(details)
        details_label.setFont(QFont("Arial", 11))
        details_label.setStyleSheet(f"color: {TEXT_COLOR}; opacity: 0.85; background: transparent;")
        details_label.setWordWrap(True)
        layout.addWidget(details_label)
        
        return frame
    
    def add_activity(self, action, filename):
        """Add activity entry (for future file operation tracking)."""
        # This method can be expanded later for file operations
        pass
