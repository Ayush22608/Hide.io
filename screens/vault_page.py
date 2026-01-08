"""
Vault page - Main file management interface
"""
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout,
    QScrollArea, QFileDialog, QGridLayout, QFrame, QMenu, QSizePolicy
)
from PyQt5.QtGui import QFont, QFontMetrics
from PyQt5.QtCore import Qt
from utils.constants import (
    BACKGROUND_COLOR, TEXT_COLOR, BUTTON_COLOR, BUTTON_HOVER_COLOR,
    BORDER_COLOR, BUTTON_RADIUS
)
from utils.file_encryption import FileEncryption
from pathlib import Path


class VaultPage(QWidget):
    """Vault page with file management."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_screen = parent
        self.file_encryption = None
        self.current_category = None
        self.selected_files = set()
        
        self._create_ui()
    
    def _create_ui(self):
        """Create vault UI with professional design."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 35, 40, 35)
        layout.setSpacing(22)
        
        # Header block with premium styling
        header_frame = QFrame()
        header_frame.setObjectName("VaultHeader")
        header_frame.setStyleSheet(f"""
            QFrame#VaultHeader {{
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
        header_inner.setSpacing(20)

        vault_title = QLabel("🏦 Vault Homepage")
        vault_title.setFont(QFont("Arial", 26, QFont.Bold))
        vault_title.setStyleSheet(f"color: {TEXT_COLOR}; letter-spacing: 0.8px; padding: 2px 6px; background: transparent;")
        vault_title.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        header_inner.addWidget(vault_title)

        header_inner.addStretch()

        # Action buttons with premium styling
        add_file_btn = QPushButton("➕ Add File")
        add_file_btn.setFixedSize(130, 42)
        add_file_btn.setCursor(Qt.PointingHandCursor)
        add_file_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 {BUTTON_COLOR}, stop:1 rgba(82, 255, 168, 0.85));
                color: #000000;
                border-radius: 11px;
                padding: 8px 22px;
                font-weight: bold;
                font-size: 13px;
                border: 1px solid rgba(255,255,255,0.15);
            }}
            QPushButton:hover {{
                background: {BUTTON_HOVER_COLOR};
            }}
        """)
        add_file_btn.clicked.connect(self.add_file)
        header_inner.addWidget(add_file_btn)

        add_folder_btn = QPushButton("📁 Add Folder")
        add_folder_btn.setFixedSize(140, 42)
        add_folder_btn.setCursor(Qt.PointingHandCursor)
        add_folder_btn.setStyleSheet(f"""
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
        add_folder_btn.clicked.connect(self.add_folder)
        header_inner.addWidget(add_folder_btn)

        layout.addWidget(header_frame)
        
        # Category tabs (horizontal)
        category_layout = QHBoxLayout()
        category_layout.setSpacing(12)
        
        self.category_buttons = {}
        categories = [
            ("All Files", None),
            ("📄 Documents", "documents"),
            ("🖼️ Images", "images"),
            ("🎬 Videos", "videos"),
            ("🎵 Audio", "audio"),
            ("📦 Archives", "archives"),
            ("📦 Others", "other")
        ]
        
        for label, category in categories:
            btn = QPushButton(label)
            btn.setFixedHeight(42)
            btn.setMinimumWidth(120)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setCheckable(True)
            if category is None:
                btn.setChecked(True)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: #1a1a1a;
                    color: {TEXT_COLOR};
                    border: 1px solid rgba(82, 255, 168, 0.15);
                    border-radius: 21px;
                    padding: 8px 24px;
                    font-size: 13px;
                    font-weight: 600;
                    letter-spacing: 0.4px;
                }}
                QPushButton:hover {{
                    background-color: #252525;
                    border: 1px solid rgba(82, 255, 168, 0.3);
                }}
                QPushButton:checked {{
                    background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                                stop:0 {BUTTON_COLOR}, stop:1 rgba(82, 255, 168, 0.9));
                    color: #000000;
                    border: 1px solid {BUTTON_COLOR};
                    font-weight: bold;
                }}
            """)
            btn.clicked.connect(lambda checked, c=category, b=btn: self.filter_by_category(c, b))
            category_layout.addWidget(btn)
            self.category_buttons[category] = btn
        
        category_layout.addStretch()
        layout.addLayout(category_layout)
        
        # Stats bar with pill design
        self.stats_label = QLabel()
        self.stats_label.setFont(QFont("Arial", 11, QFont.Bold))
        self.stats_label.setStyleSheet(f"""
            color: {TEXT_COLOR};
            background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                       stop:0 rgba(82, 255, 168, 0.12), stop:1 rgba(82, 255, 168, 0.06));
            padding: 10px 20px;
            border-radius: 14px;
            border: 1px solid rgba(82, 255, 168, 0.2);
        """)
        layout.addWidget(self.stats_label)
        
        # Bulk actions bar (hidden by default)
        self.bulk_actions_frame = QFrame()
        self.bulk_actions_frame.setVisible(False)
        self.bulk_actions_frame.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                           stop:0 rgba(82, 255, 168, 0.15), stop:1 rgba(82, 255, 168, 0.08));
                border-radius: 14px;
                border: 1px solid rgba(82, 255, 168, 0.3);
                padding: 8px 16px;
            }}
        """)
        
        bulk_layout = QHBoxLayout(self.bulk_actions_frame)
        bulk_layout.setContentsMargins(12, 8, 12, 8)
        bulk_layout.setSpacing(12)
        
        self.selected_count_label = QLabel("0 files selected")
        self.selected_count_label.setFont(QFont("Arial", 11, QFont.Bold))
        self.selected_count_label.setStyleSheet(f"color: {TEXT_COLOR}; background: transparent;")
        bulk_layout.addWidget(self.selected_count_label)
        
        bulk_layout.addStretch()
        
        # Bulk decrypt button
        bulk_decrypt_btn = QPushButton("🔓 Decrypt Selected")
        bulk_decrypt_btn.setFixedSize(150, 36)
        bulk_decrypt_btn.setCursor(Qt.PointingHandCursor)
        bulk_decrypt_btn.setStyleSheet(f"""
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
        bulk_decrypt_btn.clicked.connect(self.bulk_decrypt_files)
        bulk_layout.addWidget(bulk_decrypt_btn)
        
        # Bulk delete button
        bulk_delete_btn = QPushButton("🗑️ Delete Selected")
        bulk_delete_btn.setFixedSize(140, 36)
        bulk_delete_btn.setCursor(Qt.PointingHandCursor)
        bulk_delete_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(255, 107, 107, 0.8), stop:1 rgba(230, 80, 80, 0.7));
                color: #FFFFFF;
                border-radius: 10px;
                font-weight: bold;
                font-size: 12px;
                border: 1px solid rgba(255, 255, 255, 0.15);
            }
            QPushButton:hover {
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(255, 140, 140, 1), stop:1 rgba(255, 100, 100, 0.95));
            }
        """)
        bulk_delete_btn.clicked.connect(self.bulk_delete_files)
        bulk_layout.addWidget(bulk_delete_btn)
        
        # Clear selection button
        clear_btn = QPushButton("✖ Clear")
        clear_btn.setFixedSize(80, 36)
        clear_btn.setCursor(Qt.PointingHandCursor)
        clear_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: #282828;
                color: {TEXT_COLOR};
                border-radius: 10px;
                border: 1px solid rgba(82, 255, 168, 0.25);
                font-weight: bold;
                font-size: 12px;
            }}
            QPushButton:hover {{
                background-color: #353535;
            }}
        """)
        clear_btn.clicked.connect(self.clear_selection)
        bulk_layout.addWidget(clear_btn)
        
        layout.addWidget(self.bulk_actions_frame)
        
        # Message label
        self.message_label = QLabel("")
        self.message_label.setStyleSheet("color: #51CF66; font-weight: bold;")
        self.message_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.message_label)
        
        # File grid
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
        
        self.file_container = QWidget()
        self.file_layout = QVBoxLayout(self.file_container)
        self.file_layout.setSpacing(0)
        self.file_layout.setContentsMargins(0, 0, 0, 0)
        
        self.scroll.setWidget(self.file_container)
        layout.addWidget(self.scroll)
    
    def set_file_encryption(self, file_encryption):
        """Set the file encryption instance."""
        self.file_encryption = file_encryption
        self.refresh_display()
    
    def refresh_display(self):
        """Refresh file display and stats."""
        if not self.file_encryption:
            return
        
        # Update stats
        stats = self.file_encryption.get_stats()
        total_size_mb = stats["total_size"] / (1024 * 1024)
        self.stats_label.setText(
            f"Total files: {stats['total_files']} | Total size: {total_size_mb:.2f} MB"
        )
        
        # Refresh file cards
        self._refresh_file_display()
    
    def _refresh_file_display(self):
        """Refresh the file grid display with responsive columns."""
        if not self.file_encryption:
            return
        
        # Clear existing widgets
        while self.file_layout.count():
            item = self.file_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Process pending delete events to ensure widgets are cleared
        from PyQt5.QtWidgets import QApplication
        QApplication.processEvents()
        
        # Get files
        files = self.file_encryption.get_all_files(self.current_category)
        
        if not files:
            # Create clickable empty state frame that fills entire space
            no_files_frame = QFrame()
            no_files_frame.setCursor(Qt.PointingHandCursor)
            no_files_frame.setStyleSheet(f"""
                QFrame {{
                    background-color: rgba(82, 255, 168, 0.05);
                    border-radius: 20px;
                    border: 2px dashed rgba(82, 255, 168, 0.2);
                }}
                QFrame:hover {{
                    background-color: rgba(82, 255, 168, 0.08);
                    border: 2px dashed rgba(82, 255, 168, 0.35);
                }}
            """)
            
            # Make frame fill entire available space
            no_files_frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            no_files_frame.setMinimumHeight(400)
            
            # Add label inside frame
            frame_layout = QVBoxLayout(no_files_frame)
            frame_layout.setContentsMargins(50, 50, 50, 50)
            
            no_files_label = QLabel("📁\n\nNo files in vault\n\nClick here or '+ Add File' to secure your first file")
            no_files_label.setFont(QFont("Arial", 15))
            no_files_label.setStyleSheet(f"""
                color: {TEXT_COLOR};
                opacity: 0.6;
                background: transparent;
                border: none;
            """)
            no_files_label.setAlignment(Qt.AlignCenter)
            frame_layout.addWidget(no_files_label)
            
            # Make the frame clickable to add files
            no_files_frame.mousePressEvent = lambda event: self.add_file()
            
            # Add frame to layout to fill entire space
            self.file_layout.addWidget(no_files_frame)
            return
        
        # Create grid widget for file cards
        grid_widget = QWidget()
        grid_layout = QGridLayout(grid_widget)
        grid_layout.setSpacing(22)
        grid_layout.setContentsMargins(0, 0, 0, 0)
        grid_layout.setAlignment(Qt.AlignTop)
        
        # Determine responsive column count
        card_width = 200
        spacing = grid_layout.spacing()
        usable_width = max(300, self.width() - 80)  # subtract margins
        max_cols = max(1, min(6, usable_width // (card_width + spacing)))

        row, col = 0, 0
        
        for file_info in files:
            card = self._create_file_card(file_info)
            grid_layout.addWidget(card, row, col, Qt.AlignTop)
            card.show()  # Explicitly show the widget
            
            col += 1
            if col >= max_cols:
                col = 0
                row += 1
        
        # Add stretch to push cards to top and distribute evenly
        grid_layout.setRowStretch(row + 1, 1)
        
        # Add equal stretch to all columns for even distribution
        for c in range(max_cols):
            grid_layout.setColumnStretch(c, 1)
        
        # Add grid widget to main layout
        self.file_layout.addWidget(grid_widget)
        
        # Update layout
        self.file_container.updateGeometry()
    
    def _create_file_card(self, file_info):
        """Create a premium file card with stunning visuals."""
        file_id = file_info["id"]
        is_selected = file_id in self.selected_files
        
        card = QFrame()
        card.setFixedSize(200, 240)
        card.setObjectName("VaultFileCard")
        card.setProperty("file_id", file_id)
        
        border_color = "rgba(255, 100, 100, 0.9)" if is_selected else "rgba(82, 255, 168, 0.2)"
        border_width = "4px" if is_selected else "1px"
        
        card.setStyleSheet(f"""
            QFrame#VaultFileCard {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(28, 28, 28, 0.9), stop:1 rgba(21, 21, 21, 0.85));
                border: {border_width} solid {border_color};
                border-radius: 16px;
            }}
            QFrame#VaultFileCard:hover {{
                border: 2px solid rgba(82, 255, 168, 0.5);
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(34, 34, 34, 0.95), stop:1 rgba(26, 26, 26, 0.9));
            }}
        """)
        
        # Add click handler for selection
        card.mousePressEvent = lambda event, c=card: self.toggle_file_selection(file_id, event, c)

        # Enhanced shadow effect
        try:
            from PyQt5.QtWidgets import QGraphicsDropShadowEffect
            shadow = QGraphicsDropShadowEffect(card)
            shadow.setBlurRadius(24)
            shadow.setOffset(0, 6)
            shadow.setColor(Qt.black)
            card.setGraphicsEffect(shadow)
        except Exception:
            pass
        
        layout = QVBoxLayout(card)
        layout.setContentsMargins(14, 16, 14, 14)
        layout.setSpacing(12)
        
        # File icon with background
        icon_frame = QFrame()
        icon_frame.setFixedHeight(80)
        icon_frame.setStyleSheet("""
            background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:1,
                       stop:0 rgba(82, 255, 168, 0.12), stop:1 rgba(82, 255, 168, 0.06));
            border-radius: 14px;
            border: 1px solid rgba(82, 255, 168, 0.2);
        """)
        icon_layout = QVBoxLayout(icon_frame)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        icon_label = QLabel(file_info["emoji"])
        icon_label.setFont(QFont("Arial", 42))
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet("background: transparent; border: none;")
        icon_layout.addWidget(icon_label)
        layout.addWidget(icon_frame)
        
        # File name with proper truncation and elision
        original_name = file_info["name"]
        name_label = QLabel()
        name_label.setFont(QFont("Arial", 10, QFont.Bold))
        name_label.setStyleSheet(f"""
            color: {TEXT_COLOR}; 
            background: transparent; 
            padding: 6px 8px; 
            border: none;
        """)
        name_label.setAlignment(Qt.AlignCenter)
        name_label.setWordWrap(False)
        name_label.setMaximumWidth(172)
        
        # Use QFontMetrics to elide text properly
        fm = QFontMetrics(name_label.font())
        elided_text = fm.elidedText(original_name, Qt.ElideMiddle, 172)
        name_label.setText(elided_text)
        
        layout.addWidget(name_label)
        
        # Calculate file size and date for tooltip
        size_mb = file_info["size"] / (1024 * 1024)
        if size_mb < 1:
            size_str = f"{file_info['size'] / 1024:.1f} KB"
        else:
            size_str = f"{size_mb:.1f} MB"
        
        date_str = file_info["date"][:10]
        category_str = file_info.get('category', 'other').capitalize()
        
        # Action buttons container
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(8)
        buttons_layout.setContentsMargins(0, 4, 0, 0)
        
        # Decrypt button
        decrypt_btn = QPushButton("🔓")
        decrypt_btn.setFixedSize(76, 38)
        decrypt_btn.setCursor(Qt.PointingHandCursor)
        
        # Enhanced tooltip styling for decrypt button
        decrypt_tooltip = f"""<div style='padding: 8px 12px; background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1, stop:0 rgba(28, 28, 28, 0.98), stop:1 rgba(18, 18, 18, 0.98)); border-radius: 8px; border: 2px solid {BUTTON_COLOR};'>
<p style='margin: 0; font-weight: bold; font-size: 12px; color: {BUTTON_COLOR};'>🔓 Decrypt & Save</p>
</div>"""
        decrypt_btn.setToolTip(decrypt_tooltip)
        
        decrypt_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 {BUTTON_COLOR}, stop:1 rgba(82, 255, 168, 0.85));
                color: #000000;
                border-radius: 10px;
                font-size: 16px;
                border: 1px solid rgba(255,255,255,0.15);
            }}
            QPushButton:hover {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(100, 255, 180, 1), stop:1 rgba(82, 255, 168, 0.95));
                border: 2px solid rgba(255,255,255,0.3);
                font-size: 17px;
            }}
            QPushButton:pressed {{
                background: rgba(82, 255, 168, 0.7);
                font-size: 15px;
            }}
        """)
        decrypt_btn.clicked.connect(lambda: self.decrypt_file(file_info["id"]))
        buttons_layout.addWidget(decrypt_btn)
        
        # Delete button
        delete_btn = QPushButton("🗑️")
        delete_btn.setFixedSize(76, 38)
        delete_btn.setCursor(Qt.PointingHandCursor)
        
        # Enhanced tooltip styling for delete button
        delete_tooltip = f"""<div style='padding: 8px 12px; background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1, stop:0 rgba(28, 28, 28, 0.98), stop:1 rgba(18, 18, 18, 0.98)); border-radius: 8px; border: 2px solid rgba(255, 107, 107, 0.8);'>
<p style='margin: 0; font-weight: bold; font-size: 12px; color: #FF6B6B;'>🗑️ Delete File</p>
</div>"""
        delete_btn.setToolTip(delete_tooltip)
        
        delete_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(255, 107, 107, 0.8), stop:1 rgba(230, 80, 80, 0.7));
                color: #FFFFFF;
                border-radius: 10px;
                font-size: 16px;
                border: 1px solid rgba(255, 255, 255, 0.15);
            }}
            QPushButton:hover {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(255, 140, 140, 1), stop:1 rgba(255, 100, 100, 0.95));
                border: 2px solid rgba(255, 255, 255, 0.3);
                font-size: 17px;
            }}
            QPushButton:pressed {{
                background: rgba(255, 80, 80, 0.6);
                font-size: 15px;
            }}
        """)
        delete_btn.clicked.connect(lambda: self.delete_file(file_info["id"]))
        buttons_layout.addWidget(delete_btn)
        
        layout.addLayout(buttons_layout)
        
        # Enhanced tooltip with full metadata on hover
        tooltip_text = f"""<div style='padding: 14px 16px; background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1, stop:0 rgba(28, 28, 28, 0.98), stop:1 rgba(18, 18, 18, 0.98)); border-radius: 12px; border: 2px solid rgba(82, 255, 168, 0.4);'>
<p style='margin: 4px 0 8px 0; font-weight: bold; font-size: 13px; color: {BUTTON_COLOR}; letter-spacing: 0.3px;'>📄 {original_name}</p>
<hr style='border: none; border-top: 1.5px solid rgba(82, 255, 168, 0.25); margin: 8px 0;'>
<p style='margin: 6px 0; font-size: 11.5px; color: #E8E8E8;'><span style='color: {BUTTON_COLOR}; font-weight: bold;'>Size:</span> {size_str}</p>
<p style='margin: 6px 0; font-size: 11.5px; color: #E8E8E8;'><span style='color: {BUTTON_COLOR}; font-weight: bold;'>Added:</span> {date_str}</p>
<p style='margin: 6px 0; font-size: 11.5px; color: #E8E8E8;'><span style='color: {BUTTON_COLOR}; font-weight: bold;'>Category:</span> {category_str}</p>
</div>"""
        
        # Set tooltip on card and all child elements for consistent display
        card.setToolTip(tooltip_text)
        icon_frame.setToolTip(tooltip_text)
        icon_label.setToolTip(tooltip_text)
        name_label.setToolTip(tooltip_text)
        
        return card

    def resizeEvent(self, event):
        """Trigger layout recalculation on resize for responsiveness."""
        super().resizeEvent(event)
        # Avoid excessive refresh when encryption not ready
        if self.file_encryption:
            self._refresh_file_display()
    
    def _show_file_menu(self, pos, file_id, card):
        """Show context menu for file card."""
        menu = QMenu(self)
        menu.setStyleSheet(f"""
            QMenu {{
                background-color: #1a1a1a;
                color: {TEXT_COLOR};
                border: 1px solid {BORDER_COLOR};
            }}
            QMenu::item:selected {{
                background-color: #2a2a2a;
            }}
        """)
        
        decrypt_action = menu.addAction("🔓 Decrypt & Save")
        delete_action = menu.addAction("🗑️ Delete")
        
        action = menu.exec_(card.mapToGlobal(pos))
        
        if action == decrypt_action:
            self.decrypt_file(file_id)
        elif action == delete_action:
            self.delete_file(file_id)
    
    def filter_by_category(self, category, button):
        """Filter files by category."""
        self.current_category = category
        
        # Update button states
        for cat, btn in self.category_buttons.items():
            btn.setChecked(cat == category)
        
        self._refresh_file_display()
    
    def add_file(self):
        """Add files to the vault (supports multiple selection)."""
        if not self.file_encryption:
            self.show_message("⚠ Encryption not initialized", "error")
            return
        
        file_paths, _ = QFileDialog.getOpenFileNames(
            self,
            "Select Files to Encrypt (Multiple selection enabled)",
            str(Path.home()),
            "All Files (*.*)"
        )
        
        if file_paths:
            success_count = 0
            total_count = len(file_paths)
            
            self.show_message(f"⏳ Encrypting {total_count} file{'s' if total_count != 1 else ''}...", "info")
            
            for file_path in file_paths:
                success, message, file_id = self.file_encryption.encrypt_file(file_path)
                if success:
                    success_count += 1
            
            self.refresh_display()
            
            if success_count == total_count:
                self.show_message(f"✓ {success_count} file{'s' if success_count != 1 else ''} encrypted successfully", "success")
            else:
                self.show_message(f"⚠ {success_count}/{total_count} files encrypted successfully", "error")
    
    def add_folder(self):
        """Add entire folder to the vault."""
        if not self.file_encryption:
            self.show_message("⚠ Encryption not initialized", "error")
            return
        
        folder_path = QFileDialog.getExistingDirectory(
            self,
            "Select Folder to Encrypt",
            str(Path.home())
        )
        
        if folder_path:
            self.show_message("⏳ Encrypting folder... Please wait", "info")
            
            success, message, file_ids = self.file_encryption.encrypt_folder(folder_path)
            
            if success:
                self.show_message(f"✓ {message}", "success")
                self.refresh_display()
            else:
                self.show_message(f"✗ {message}", "error")
    
    def decrypt_file(self, file_id):
        """Decrypt a file from the vault."""
        if not self.file_encryption:
            return
        
        success, message, output_path = self.file_encryption.decrypt_file(file_id)
        
        if success:
            self.show_message(f"✓ File decrypted to Downloads folder", "success")
        else:
            self.show_message(f"✗ {message}", "error")
    
    def delete_file(self, file_id):
        """Delete a file from the vault."""
        if not self.file_encryption:
            return
        
        success, message = self.file_encryption.delete_file(file_id)
        
        if success:
            self.show_message(f"✓ {message}", "success")
            self.refresh_display()
        else:
            self.show_message(f"✗ {message}", "error")
    
    def toggle_file_selection(self, file_id, event, card):
        """Toggle file selection on click."""
        # Only toggle selection on left click
        if event.button() == Qt.LeftButton:
            if file_id in self.selected_files:
                self.selected_files.remove(file_id)
            else:
                self.selected_files.add(file_id)
            
            self._update_selection_ui()
            
            # Update the clicked card's styling
            self._update_card_selection_style(card, file_id)
    
    def _update_selection_ui(self):
        """Update the selection UI based on selected files."""
        count = len(self.selected_files)
        if count > 0:
            self.selected_count_label.setText(f"{count} file{'s' if count != 1 else ''} selected")
            self.bulk_actions_frame.setVisible(True)
        else:
            self.bulk_actions_frame.setVisible(False)
    
    def _update_card_selection_style(self, card, file_id):
        """Update a single card's selection styling without full refresh."""
        is_selected = file_id in self.selected_files
        border_color = "rgba(255, 100, 100, 0.9)" if is_selected else "rgba(82, 255, 168, 0.2)"
        border_width = "4px" if is_selected else "1px"
        
        card.setStyleSheet(f"""
            QFrame#VaultFileCard {{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(28, 28, 28, 0.9), stop:1 rgba(21, 21, 21, 0.85));
                border: {border_width} solid {border_color};
                border-radius: 16px;
            }}
            QFrame#VaultFileCard:hover {{
                border: 2px solid rgba(82, 255, 168, 0.5);
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,
                           stop:0 rgba(34, 34, 34, 0.95), stop:1 rgba(26, 26, 26, 0.9));
            }}
        """)
    
    def clear_selection(self):
        """Clear all selected files."""
        self.selected_files.clear()
        self._update_selection_ui()
        self._refresh_file_display()
    
    def bulk_decrypt_files(self):
        """Decrypt all selected files."""
        if not self.file_encryption or not self.selected_files:
            return
        
        count = len(self.selected_files)
        success_count = 0
        
        for file_id in list(self.selected_files):
            success, message, output_path = self.file_encryption.decrypt_file(file_id)
            if success:
                success_count += 1
        
        self.clear_selection()
        
        if success_count == count:
            self.show_message(f"✓ {count} file{'s' if count != 1 else ''} decrypted successfully", "success")
        else:
            self.show_message(f"⚠ {success_count}/{count} files decrypted", "error")
    
    def bulk_delete_files(self):
        """Delete all selected files."""
        if not self.file_encryption or not self.selected_files:
            return
        
        count = len(self.selected_files)
        success_count = 0
        
        for file_id in list(self.selected_files):
            success, message = self.file_encryption.delete_file(file_id)
            if success:
                success_count += 1
        
        self.clear_selection()
        self.refresh_display()
        
        if success_count == count:
            self.show_message(f"✓ {count} file{'s' if count != 1 else ''} deleted successfully", "success")
        else:
            self.show_message(f"⚠ {success_count}/{count} files deleted", "error")
    
    def show_message(self, text, msg_type="success"):
        """Show a temporary message."""
        colors = {
            "success": "#51CF66",
            "error": "#FF6B6B",
            "info": "#4A90E2"
        }
        self.message_label.setStyleSheet(f"color: {colors.get(msg_type, colors['success'])}; font-weight: bold;")
        self.message_label.setText(text)
        
        # Clear message after delay
        from PyQt5.QtCore import QTimer
        delay = 5000 if msg_type == "info" else 3000
        QTimer.singleShot(delay, lambda: self.message_label.setText(""))
