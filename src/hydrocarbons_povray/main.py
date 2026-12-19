import argparse
from pathlib import Path
from typing import Sequence

from hydrocarbons_povray.molecule import generate_bonds, molecule_parser
from hydrocarbons_povray.povray import Writer, find_povray_executable, render_pov_file


def build_parser() -> argparse.ArgumentParser:
    """Create the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="hydrocarbons-povray",
        description="Generate and render POV-Ray scenes for linear hydrocarbons.",
    )
    parser.add_argument(
        "-m",
        "--molecule",
        required=True,
        help="Hydrocarbon formula (for example, C2H6).",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="output.pov",
        help="Path for the generated POV-Ray scene.",
    )
    parser.add_argument(
        "-r",
        "--render",
        action="store_true",
        help="Render the scene to a PNG after generating it.",
    )
    parser.add_argument(
        "-d",
        "--dimensions",
        default="800x600",
        help="Render dimensions in WIDTHxHEIGHT format (default: 800x600).",
    )
    parser.add_argument(
        "--povray-path",
        "--povray_path",
        dest="povray_path",
        help="Path to the POV-Ray executable; when not given it is searched on PATH.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    atoms = molecule_parser(args.molecule)
    bonds = generate_bonds(atoms)

    writer = Writer(bonds, atoms, args.output)
    writer.write_to_file()

    if args.render:
        executable = find_povray_executable(args.povray_path)
        output_png = str(Path(args.output).with_suffix(".png"))
        render_pov_file(
            executable,
            args.output,
            output_png,
            args.dimensions,
        )


if __name__ == "__main__":
    main()
