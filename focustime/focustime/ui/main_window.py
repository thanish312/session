# focustime/ui/main_window.py
import platform
import subprocess
import os
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                               QPushButton, QLabel, QMessageBox)
from PySide6.QtCore import Qt
from .widgets import CircularSlider
from ..utils.paths import get_blocklist_path

class MainWindow(QMainWindow):
    def __init__(self, engine):
        super().__init__()
        self.engine = engine
        self.init_ui()
        self.connect_signals()

    def init_ui(self):
        self.setWindowTitle("FocusTime")
        self.setMinimumSize(400, 600)
        self.setStyleSheet(self.get_stylesheet())
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QVBoxLayout(main_widget)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        self.slider = CircularSlider()
        self.slider.set_value(self.engine.work_minutes)
        
        time_display_layout = QVBoxLayout(self.slider)
        time_display_layout.setSpacing(0)
        time_display_layout.setAlignment(Qt.AlignCenter)
        
        self.minute_label = QLabel(f"{self.engine.work_minutes:02d}")
        self.minute_label.setObjectName("minuteLabel")
        self.second_label = QLabel("00")
        self.second_label.setObjectName("secondLabel")
        
        time_display_layout.addWidget(self.minute_label, 0, Qt.AlignHCenter)
        time_display_layout.addWidget(self.second_label, 0, Qt.AlignHCenter)
        layout.addWidget(self.slider)

        break_layout = QHBoxLayout()
        break_label = QLabel("Break:")
        break_label.setObjectName("breakLabel")
        self.break_val_label = QLabel(f"{self.engine.break_minutes} min")
        self.break_val_label.setObjectName("breakValueLabel")
        minus_btn = QPushButton("-")
        plus_btn = QPushButton("+")
        minus_btn.setObjectName("breakButton")
        plus_btn.setObjectName("breakButton")
        minus_btn.clicked.connect(lambda: self.update_break_value(-1))
        plus_btn.clicked.connect(lambda: self.update_break_value(1))
        
        break_layout.addStretch()
        break_layout.addWidget(break_label)
        break_layout.addWidget(minus_btn)
        break_layout.addWidget(self.break_val_label)
        break_layout.addWidget(plus_btn)
        break_layout.addStretch()
        layout.addLayout(break_layout)

        self.start_btn = QPushButton("START FOCUSING")
        self.start_btn.setObjectName("startButton")
        layout.addWidget(self.start_btn)

        util_layout = QHBoxLayout()
        self.edit_btn = QPushButton("Edit Block List")
        self.unblock_btn = QPushButton("Force Unblock All")
        util_layout.addWidget(self.edit_btn)
        util_layout.addWidget(self.unblock_btn)
        layout.addLayout(util_layout)

    def connect_signals(self):
        # UI controls -> Engine
        self.slider.valueChanged.connect(self.engine.set_work_minutes)
        self.start_btn.clicked.connect(self.engine.toggle_session)
        self.unblock_btn.clicked.connect(self.force_unblock)
        self.edit_btn.clicked.connect(self.edit_block_list)

        # Engine -> UI
        self.engine.countdown_tick.connect(self.update_time_labels)
        self.engine.session_changed.connect(self.update_session_state_ui)
        self.engine.progress_updated.connect(self.slider.set_progress)

    def update_time_labels(self, minutes, seconds):
        self.minute_label.setText(f"{minutes:02d}")
        self.second_label.setText(f"{seconds:02d}")

    def update_session_state_ui(self, session_type, is_active):
        self.slider.is_enabled = not is_active
        self.start_btn.setText(f"STOP {session_type.upper()}" if is_active else "START FOCUSING")

    def update_break_value(self, delta):
        if not self.engine.session_active:
            self.engine.update_break_minutes(delta)
            self.break_val_label.setText(f"{self.engine.break_minutes} min")

    def force_unblock(self):
        if self.engine.blocker:
            if self.engine.blocker.unblock():
                QMessageBox.information(self, "Success", "Sites have been unblocked.")
                if self.engine.session_active:
                    self.engine.end_session(interrupted=True)
            else:
                QMessageBox.warning(self, "Error", "Could not unblock sites. Check logs.")

    def edit_block_list(self):
        filepath = get_blocklist_path()
        try:
            if platform.system() == "Windows": os.startfile(filepath)
            elif platform.system() == "Darwin": subprocess.run(["open", filepath], check=True)
            else: subprocess.run(["xdg-open", filepath], check=True)
        except Exception:
            QMessageBox.warning(self, "Error Opening File", f"Could not open block list.\nManually edit at:\n{filepath}")

    def get_stylesheet(self):
        return """
            QMainWindow, QWidget { background-color: #2D2D2D; font-family: 'SF Pro Display', 'Helvetica', 'Arial'; }
            #minuteLabel { color: white; font-size: 84px; font-weight: bold; }
            #secondLabel { color: #A9A9A9; font-size: 24px; font-weight: bold; margin-top: -10px; }
            #breakLabel { font-size: 16px; color: #A9A9A9; }
            #breakValueLabel { font-size: 16px; font-weight: bold; color: white; min-width: 50px; text-align: center; }
            #breakButton { font-size: 18px; font-weight: bold; color: white; background-color: #555; border: none; border-radius: 8px; max-width: 35px; min-height: 35px; }
            #breakButton:hover { background-color: #666; }
            #startButton { background-color: #E53935; color: white; font-size: 16px; font-weight: bold; padding: 18px; border: none; border-radius: 12px; }
            #startButton:hover { background-color: #C62828; }
            QPushButton { background-color: #3D3D3D; color: #A9A9A9; border: none; border-radius: 8px; padding: 10px; font-size: 12px; }
            QPushButton:hover { background-color: #4D4D4D; }
        """