# focustime/app.py
import sys
import os
from PySide6.QtWidgets import QApplication

from .core.engine import FocusEngine
from .services.blocking import HostFileBlocker
from .ui.main_window import MainWindow
from .utils.paths import resource_path

def run():
    app = QApplication(sys.argv)

    # Define the path to the helper script, assuming it's in the project root
    helper_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "focustime-helper"))

    # 1. Create services
    blocker = HostFileBlocker(helper_path=helper_path)

    # 2. Create the core engine and inject the blocker service
    engine = FocusEngine(blocker=blocker)

    # 3. Create the UI and inject the engine
    window = MainWindow(engine=engine)
    
    window.show()
    sys.exit(app.exec())