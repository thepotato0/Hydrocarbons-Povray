
import pytest
from collections import Counter

from hydrocarbons_povray.molecule import generate_bonds


def make_atoms(carbon, hydrogen):
    return {
        "Carbon": carbon,
        "Hydrogen": hydrogen,
    }


def validate_bonds(atoms, bonds):
    """Check atom counts and chemical valences."""

    valences = Counter()
    atom_types = {}

    for atom_type, count in (
        ("C", atoms["Carbon"]),
        ("H", atoms["Hydrogen"]),
    ):
        for i in range(1, count + 1):
            atom_types[f"{atom_type}{i}"] = atom_type

    # Check every bond and calculate atom valences.
    for atom_a, atom_b, order in bonds:
        assert atom_a in atom_types, f"Unknown atom: {atom_a}"
        assert atom_b in atom_types, f"Unknown atom: {atom_b}"
        assert order in (1, 2, 3)

        # Hydrogen can only form single bonds.
        if atom_types[atom_a] == "H" or atom_types[atom_b] == "H":
            assert order == 1

        valences[atom_a] += order
        valences[atom_b] += order

    # Every atom must have its expected valence.
    for atom, atom_type in atom_types.items():
        expected = 4 if atom_type == "C" else 1
        assert valences[atom] == expected, (
            f"{atom} has valence {valences[atom]}, "
            f"expected {expected}"
        )

    # Every expected atom must participate in the structure.
    assert set(valences) == set(atom_types)


# ----------------------------------------
# Saturated hydrocarbons (alkanes)
# ----------------------------------------

@pytest.mark.parametrize(
    "carbon, hydrogen",
    [
        (1, 4),    # Methane
        (2, 6),    # Ethane
        (3, 8),    # Propane
        (4, 10),   # Butane
        (5, 12),   # Pentane
        (6, 14),   # Hexane
        (8, 18),   # Octane
        (10, 22),  # Decane
        (12, 26),  # Dodecane
    ],
)
def test_alkanes(carbon, hydrogen):
    atoms = make_atoms(carbon, hydrogen)

    bonds = generate_bonds(atoms)

    validate_bonds(atoms, bonds)


# ----------------------------------------
# Unsaturated hydrocarbons
# ----------------------------------------

@pytest.mark.parametrize(
    "carbon, hydrogen",
    [
        (2, 4),  # Ethene
        (3, 6),  # Propene
        (4, 8),  # Butene
        (2, 2),  # Ethyne
        (3, 4),  # Propyne
        (4, 6),  # Butyne
    ],
)
def test_unsaturated_linear_hydrocarbons(carbon, hydrogen):
    atoms = make_atoms(carbon, hydrogen)

    bonds = generate_bonds(atoms)

    validate_bonds(atoms, bonds)


# ----------------------------------------
# Invalid molecular formulas
# ----------------------------------------

@pytest.mark.parametrize(
    "carbon, hydrogen",
    [
        (0, 0),
        (1, 5),
        (2, 8),
        (3, 10),
        (2, 1),
    ],
)
def test_invalid_formulas(carbon, hydrogen):
    atoms = make_atoms(carbon, hydrogen)

    with pytest.raises(ValueError):
        generate_bonds(atoms)


# ----------------------------------------
# Bond order checks
# ----------------------------------------

def test_ethene_has_double_bond():
    atoms = make_atoms(2, 4)

    bonds = generate_bonds(atoms)

    cc_bonds = [
        order for a, b, order in bonds
        if a.startswith("C") and b.startswith("C")
    ]

    assert cc_bonds == [2]


def test_ethyne_has_triple_bond():
    atoms = make_atoms(2, 2)

    bonds = generate_bonds(atoms)

    cc_bonds = [
        order for a, b, order in bonds
        if a.startswith("C") and b.startswith("C")
    ]

    assert cc_bonds == [3]


def test_ethane_has_single_bond():
    atoms = make_atoms(2, 6)

    bonds = generate_bonds(atoms)

    cc_bonds = [
        order for a, b, order in bonds
        if a.startswith("C") and b.startswith("C")
    ]

    assert cc_bonds == [1]
