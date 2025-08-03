# focustime/services/blocking.py
import platform
import subprocess
from ..utils.paths import get_blocklist_path

class HostFileBlocker:
    def __init__(self, helper_path):
        self.helper_path = helper_path
        self.block_list_file = get_blocklist_path()

    def _get_sites(self):
        try:
            with open(self.block_list_file, 'r') as f:
                return [line.strip() for line in f if line.strip() and not line.startswith('#')]
        except FileNotFoundError:
            return []

    def _run_helper(self, action, sites=None):
        if platform.system() != "Linux":
            print("Warning: Site blocking is only implemented for Linux.")
            return True

        # Use pkexec to request admin rights graphically
        command = ["pkexec", self.helper_path, action]
        try:
            input_data = "\n".join(sites).encode('utf-8') if sites else None
            # We use capture_output to hide stdout/stderr from the console unless there's an error
            result = subprocess.run(
                command, 
                input=input_data, 
                check=True, 
                capture_output=True
            )
            return True
        except FileNotFoundError:
            print(f"Error: Helper script not found at '{self.helper_path}'")
            # Here you could emit a signal to show a user-friendly error dialog
            return False
        except subprocess.CalledProcessError as e:
            # This happens if the user cancels the password dialog or an error occurs
            error_message = e.stderr.decode()
            print(f"Helper script failed. Action: {action}. Error: {error_message}")
            return False

    def block(self):
        sites = self._get_sites()
        if not sites:
            return True
        return self._run_helper("block", sites)

    def unblock(self):
        return self._run_helper("unblock")
