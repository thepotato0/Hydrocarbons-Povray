import re

def molecule_parser(hydrocarbon_molecule: str) -> dict:
    """Parse a hydrocarbon formula and return its atom counts."""
    atoms = {
        "Carbon": 0,
        "Hydrogen": 0,
    }
    matches = re.findall(r'([CH])(\d*)', hydrocarbon_molecule)
    if not matches or ''.join(
        atom + count for atom, count in matches
    ) != hydrocarbon_molecule:
        raise ValueError("Invalid hydrocarbon formula.")
    
    for atom, count in matches:
        element = "Carbon" if atom == "C" else "Hydrogen"
        atoms[element] += int(count) if count else 1

    if atoms["Carbon"] == 0:
        raise ValueError("No carbon atoms found.")
    if atoms["Hydrogen"] == 0:
        raise ValueError("No hydrogen atoms found.")

    return atoms
