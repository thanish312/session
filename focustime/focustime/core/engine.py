# focustime/core/engine.py
import time
from PySide6.QtCore import QObject, Signal, QTimer, QUrl
from PySide6.QtMultimedia import QSoundEffect
from plyer import notification
from ..utils.paths import resource_path

class FocusEngine(QObject):
    # Signals to notify the UI of state changes
    session_changed = Signal(str, bool)  # session_type, is_active
    countdown_tick = Signal(int, int)    # minutes, seconds
    progress_updated = Signal(float)     # percentage

    def __init__(self, work_mins=25, break_mins=5, blocker=None, parent=None):
        super().__init__(parent)
        self.work_minutes = work_mins
        self.break_minutes = break_mins
        self.session_active = False
        self.current_session_type = "Work"
        
        self.blocker = blocker
        
        # --- Sound Notification Setup ---
        self.sound_effect = QSoundEffect(self)
        sound_path = resource_path("assets/timer.wav")
        self.sound_effect.setSource(QUrl.fromLocalFile(sound_path))
        self.sound_effect.setVolume(0.75) # Set volume to 75%

        self._timer = QTimer(self)
        self._timer.timeout.connect(self.update_countdown)

    def set_work_minutes(self, minutes):
        if not self.session_active:
            self.work_minutes = minutes
            self.countdown_tick.emit(minutes, 0)

    def update_break_minutes(self, delta):
        new_val = self.break_minutes + delta
        if 1 <= new_val <= 60:
            self.break_minutes = new_val

    def toggle_session(self):
        if not self.session_active:
            self.start_session("Work", self.work_minutes)
        else:
            self.end_session(interrupted=True)

    def start_session(self, session_type, duration_minutes):
        if duration_minutes == 0:
            return
        
        if session_type == "Work":
            if self.blocker and not self.blocker.block():
                return # Abort if blocking fails

        self.session_active = True
        self.current_session_type = session_type
        self.timer_end_time = time.time() + (duration_minutes * 60)
        self._timer.start(1000)
        self.session_changed.emit(session_type, True)
        self.update_countdown()

    def end_session(self, interrupted=False):
        self.session_active = False
        self._timer.stop()
        if self.current_session_type == "Work" and self.blocker:
            self.blocker.unblock()
        
        self.session_changed.emit(self.current_session_type, False)
        self.progress_updated.emit(100.0)
        self.countdown_tick.emit(self.work_minutes, 0)

    def _send_notification(self, title, message):
        try:
            icon_path = resource_path('assets/icon.png')
            notification.notify(
                title=title,
                message=message,
                app_name='FocusTime',
                app_icon=icon_path,
                timeout=10  # seconds
            )
        except Exception as e:
            print(f"Error sending notification: {e}")


    def update_countdown(self):
        remaining = max(0, self.timer_end_time - time.time())
        mins, secs = divmod(int(remaining), 60)
        self.countdown_tick.emit(mins, secs)

        total_duration = (self.work_minutes if self.current_session_type == "Work" else self.break_minutes) * 60
        progress = (remaining / total_duration) * 100 if total_duration > 0 else 0
        self.progress_updated.emit(progress)

        if remaining <= 0:
            self.sound_effect.play() # Play sound for session end
            if self.current_session_type == "Work":
                self._send_notification("Work Session Over", f"Time for a {self.break_minutes}-minute break!")
                self.start_session("Break", self.break_minutes)
            else:
                self._send_notification("Break Over", "Time to get back to work!")
                self.end_session(interrupted=False) # End the break, which unblocks