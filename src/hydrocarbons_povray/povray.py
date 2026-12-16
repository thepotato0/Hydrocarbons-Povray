import shutil

def find_povray_executable(self, povray_path=None):
        """Find the POV-Ray executable in the system PATH."""
        if povray_path:
            return povray_path

        povray_executable = shutil.which("pvengine")
        if povray_executable is None:
            raise FileNotFoundError("POV-Ray executable not found in system PATH.")
        
        return povray_executable
