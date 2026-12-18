import argparse
from hydrocarbons_povray.molecule import molecule_parser, generate_bonds
from hydrocarbons_povray.povray import find_povray_executable, render_pov_file, Writer

class App:
    def __init__(self):
        self.parse_arguments()
        self.args = self.parser.parse_args()
        atoms = molecule_parser(self.args.molecule)
        bonds = generate_bonds(atoms)
        self.povray_executable = find_povray_executable(povray_path=self.args.povray_path)
        writer = Writer(bonds, atoms, self.args.output)
        writer.write_to_file()
        render_pov_file(self.povray_executable, self.args.output, self.args.output.replace('.pov', '.png'), self.args.dimensions)

    def parse_arguments(self):
        self.parser = argparse.ArgumentParser(
            prog='hydrocarbons_povray',
            description='Generate and render POV-Ray files for hydrocarbons.'
        )
        self.parser.add_argument('-m', '--molecule', type=str, help='The hydrocarbon molecule string (e.g., C2H6).', required=True)
        self.parser.add_argument('-o', '--output', type=str, help='Output file name for the POV-Ray scene.', default='output.pov')
        self.parser.add_argument('-r', '--render', action='store_true', help='Render the POV-Ray scene after generation.')
        self.parser.add_argument('-d', '--dimensions', type=str, help='Dimensions for the POV-Ray render (e.g., 800x600).', default='800x600')
        self.parser.add_argument('--povray_path', type=str, help='Path to the POV-Ray executable. .../pvengine.exe')

if __name__ == "__main__":
    app = App()
