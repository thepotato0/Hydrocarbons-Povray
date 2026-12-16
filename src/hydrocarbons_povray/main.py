import argparse
import subprocess
from hydrocarbons_povray.molecule import molecule_parser
from povray import find_povray_executable

class App:
    def __init__(self):
        self.parse_arguments()
        self.args = self.parser.parse_args()
        atoms = molecule_parser(self.args.molecule)
        self.povray_executable = find_povray_executable(self, povray_path=self.args.povray_path)
        #run pov ray standalone
        subprocess.run([self.povray_executable])
    def parse_arguments(self):
        self.parser = argparse.ArgumentParser(
            prog='hydrocarbons_povray',
            description='Generate and render POV-Ray files for hydrocarbons.'
        )
        self.parser.add_argument('-m', '--molecule', type=str, help='The hydrocarbon molecule string (e.g., C2H6).', required=True)
        self.parser.add_argument('-o', '--output', type=str, help='Output file name for the POV-Ray scene.', default='output.pov')
        self.parser.add_argument('-r', '--render', action='store_true', help='Render the POV-Ray scene after generation.')
        self.parser.add_argument('--povray_path', type=str, help='Path to the POV-Ray executable. .../pvengine.exe')
        
if __name__ == "__main__":
    app = App()
