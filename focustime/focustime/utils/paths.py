# focustime/utils/paths.py
import os
import sys

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        # In a normal environment, the base path is one level up from utils
        base_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    return os.path.join(base_path, relative_path)

def get_config_dir():
    """ Returns the path to the user's config directory for the app. """
    home_dir = os.path.expanduser('~')
    config_dir = os.path.join(home_dir, ".config", "focustime")
    os.makedirs(config_dir, exist_ok=True)
    return config_dir

def get_blocklist_path():
    """ Returns the full path to the blocked_sites.txt file. """
    path = os.path.join(get_config_dir(), "blocked_sites.txt")
    if not os.path.exists(path):
        with open(path, 'w') as f:
            f.write("# Add one website per line\n")
            f.write("www.youtube.com\n")
            f.write("www.facebook.com\n")
            f.write("www.twitter.com\n")
    return path

