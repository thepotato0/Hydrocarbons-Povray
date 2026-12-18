import shutil
import subprocess
from string import Template
from hydrocarbons_povray.molecule import generate_carbon_positions, generate_hydrogen_positions

def find_povray_executable(povray_path=None):
    """Find the POV-Ray executable in the system PATH."""
    if povray_path:
        return povray_path

    povray_executable = shutil.which("pvengine")
    if povray_executable is None:
        raise FileNotFoundError("POV-Ray executable not found in system PATH.")

    return povray_executable

def render_pov_file(povray_executable, pov_file_path, output_file_path, dimensions):
    """Render the POV-Ray file using the specified executable."""

    width, height = dimensions.split('x')
    print(width, height)
    command = [
        povray_executable,
        "/EXIT",
        f"+W{width}",
        f"+H{height}",
        "+A",  # Anti-aliasing
        "+FN",  # Output format: PNG
        f"+O{output_file_path}",  # Output file
        pov_file_path # Input POV-Ray file
    ]
    print("POV-Ray command:", subprocess.list2cmdline(command))
    subprocess.run(command, check=True)

class Writer:
    """Class to write POV-Ray scene files."""
    def __init__(self,bonds: list, atoms: dict, output_file: str = "output.pov"):
        self.bonds = bonds
        self.atoms = atoms
        self.output_file = output_file
        self.defaults = """
        #version 3.7;
        #include "macros.inc"
        global_settings {
            assumed_gamma 1.0
        }
        """
        
        #print(self.defaults)
    @staticmethod
    def format_vector(position):
        x, y, z = position
        return f"<{x:.4f}, {y:.4f}, {z:.4f}>"
    
    def generate_positions(self):

        positions = generate_carbon_positions(
            int(self.atoms["Carbon"]),
            self.bonds,
        )

        positions = generate_hydrogen_positions(
            positions,
            self.bonds,
        )

        return positions

    def write_to_file(self):

        positions = self.generate_positions()

        scene = [self.defaults]

        # Camera
        center_x = (
            min(p[0] for p in positions.values())
            + max(p[0] for p in positions.values())
        ) / 2 if positions else 0

        scene.append(f"""
        camera {{
                location <{center_x:.3f}, 0, -10>
                look_at <{center_x:.3f}, 0, 0>
        }}

        light_source {{
        <-5, 5, -10>
        color rgb <1, 1, 1>
        }}""")

        # Generate atoms
        for atom, position in positions.items():

            vector = self.format_vector(position)

            if atom.startswith("C"):
                scene.append(f"Carbon({vector})\n")

            elif atom.startswith("H"):
                scene.append(f"Hydrogen({vector})\n")

        # Generate bonds
        for a, b, order in self.bonds:

            pos_a = self.format_vector(positions[a])
            pos_b = self.format_vector(positions[b])

            scene.append(
                f"Bond({pos_a}, {pos_b}, {order})\n"
            )

        with open(self.output_file, "w", encoding="utf-8") as file:
            file.write("\n".join(scene))

