import shutil
import subprocess

from hydrocarbons_povray.macros import MACROS
from hydrocarbons_povray.molecule import (
    generate_carbon_positions,
    generate_hydrogen_positions,
)


def find_povray_executable(povray_path: str | None = None) -> str:
    """Return an explicit POV-Ray path or locate the executable on PATH."""
    if povray_path:
        return povray_path

    for executable_name in ("pvengine", "povray"):
        povray_executable = shutil.which(executable_name)
        if povray_executable is not None:
            return povray_executable

    raise FileNotFoundError(
        "POV-Ray executable (pvengine or povray) not found in system PATH."
    )


def render_pov_file(
    povray_executable: str,
    pov_file_path: str,
    output_file_path: str,
    dimensions: str,
) -> None:
    """Render a POV-Ray scene to PNG at the requested WIDTHxHEIGHT dimensions."""
    try:
        width_text, height_text = dimensions.lower().split("x")
        width, height = int(width_text), int(height_text)
    except (AttributeError, ValueError) as error:
        raise ValueError(
            "Dimensions must be positive integers in WIDTHxHEIGHT format."
        ) from error

    if width <= 0 or height <= 0:
        raise ValueError("Dimensions must be positive integers.")

    command = [
        povray_executable,
        "/EXIT",
        f"+W{width}",
        f"+H{height}",
        "+A",
        "+FN",
        f"+O{output_file_path}",
        pov_file_path,
    ]
    subprocess.run(command, check=True)


class Writer:
    """Write atom and bond geometry as a POV-Ray scene."""

    def __init__(
        self,
        bonds: list[tuple[str, str, int]],
        atoms: dict[str, int],
        output_file: str = "output.pov",
    ):
        self.bonds = bonds
        self.atoms = atoms
        self.output_file = output_file
        self.defaults = """\
#version 3.7;
global_settings {
    assumed_gamma 1.0
}
"""

    @staticmethod
    def format_vector(position: tuple[float, float, float]) -> str:
        """Format a 3D position in POV-Ray vector syntax."""
        x, y, z = position
        return f"<{x:.4f}, {y:.4f}, {z:.4f}>"

    def generate_atom_positions(self) -> dict[str, tuple[float, float, float]]:
        """Calculate positions for all atoms in the molecule."""
        positions = generate_carbon_positions(
            self.atoms["Carbon"],
            self.bonds,
        )
        return generate_hydrogen_positions(positions, self.bonds)

    def write_to_file(self) -> None:
        """Generate the scene text and save it at the configured path."""
        positions = self.generate_atom_positions()
        scene = [self.defaults]

        center_x = (
            min(position[0] for position in positions.values())
            + max(position[0] for position in positions.values())
        ) / 2 if positions else 0

        scene.append(
            f"""
camera {{
    location <{center_x:.3f}, 0, -10>
    look_at <{center_x:.3f}, 0, 0>
}}
light_source {{
    <-5, 5, -10>
    color rgb <1, 1, 1>
}}
"""
        )
        scene.append(MACROS)

        for atom, position in positions.items():
            vector = self.format_vector(position)
            macro = "Carbon" if atom.startswith("C") else "Hydrogen"
            scene.append(f"{macro}({vector})\n")

        for atom_a, atom_b, order in self.bonds:
            position_a = self.format_vector(positions[atom_a])
            position_b = self.format_vector(positions[atom_b])
            scene.append(f"Bond({position_a}, {position_b}, {order})\n")

        with open(self.output_file, "w", encoding="utf-8") as file:
            file.write("\n".join(scene))
