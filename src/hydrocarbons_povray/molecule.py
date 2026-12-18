import re
import math
from collections import defaultdict

BOND_LENGTHS = {
    ("C", "C", 1): 1.54,
    ("C", "C", 2): 1.34,
    ("C", "C", 3): 1.20,
    ("C", "H", 1): 1.09,
}


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def mul(v, scalar):
    return tuple(x * scalar for x in v)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b) -> tuple:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def normalize(v) -> tuple:
    length = math.sqrt(dot(v, v))

    if length == 0:
        raise ValueError("Cannot normalize a zero-length vector.")

    return mul(v, 1 / length)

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


def generate_bonds(atoms: dict) -> list:
    """Generate valid bonds for a linear hydrocarbon chain."""

    n = atoms["Carbon"]
    h = atoms["Hydrogen"]

    if n < 1:
        raise ValueError("Need at least one carbon")
    if h < 0:
        raise ValueError("Hydrogen count cannot be negative")

    total_order, remainder = divmod(4 * n - h, 2)

    if remainder:
        raise ValueError("Invalid hydrogen count")

    num_cc = n - 1

    if not num_cc <= total_order <= 3 * num_cc:
        raise ValueError("Impossible C-C bond order sum")

    orders = []

    def search(index, remaining):
        if index == num_cc:
            return remaining == 0

        # Previous bond order (if any)
        previous = orders[-1] if orders else 0

        # Try higher bond orders first
        for order in range(3, 0, -1):
            if order > remaining:
                continue

            # Ensure the shared carbon doesn't exceed valence 4
            if previous + order > 4:
                continue

            orders.append(order)

            if search(index + 1, remaining - order):
                return True

            orders.pop()

        return False

    if not search(0, total_order):
        raise ValueError(
            f"C{n}H{h} cannot form a valid linear hydrocarbon"
        )

    bonds = []
    valence_used = [0] * n

    for i, order in enumerate(orders):
        bonds.append((f"C{i+1}", f"C{i+2}", order))
        valence_used[i] += order
        valence_used[i + 1] += order

    h_index = 0

    for i in range(n):
        hydrogen_count = 4 - valence_used[i]

        for _ in range(hydrogen_count):
            h_index += 1
            bonds.append((f"C{i+1}", f"H{h_index}", 1))

    assert h_index == h

    return bonds

def generate_carbon_positions(carbon_count, bonds):
    positions = {}

    if carbon_count == 0:
        return positions

    positions["C1"] = (0.0, 0.0, 0.0)

    bond_orders = {
        (a, b): order
        for a, b, order in bonds
        if a.startswith("C") and b.startswith("C")
    }

    bond_orders.update({
        (b, a): order
        for a, b, order in bonds
        if a.startswith("C") and b.startswith("C")
    })

    angle = math.radians(34)

    for i in range(1, carbon_count):
        a = f"C{i}"
        b = f"C{i + 1}"

        order = bond_orders[(a, b)]
        length = BOND_LENGTHS[("C", "C", order)]

        direction = angle if i % 2 else -angle

        displacement = (
            length * math.cos(direction),
            length * math.sin(direction),
            0.0,
        )

        positions[b] = add(positions[a], displacement)

    return positions

def generate_hydrogen_positions(positions, bonds):
    """Generate positions for hydrogen atoms based on carbon positions and bonds. Modifies the positions dictionary in place."""
    carbon_neighbors = defaultdict(list)
    hydrogen_neighbors = defaultdict(list)

    for a, b, order in bonds:

        if a.startswith("C") and b.startswith("C"):
            carbon_neighbors[a].append(b)
            carbon_neighbors[b].append(a)

        elif a.startswith("C") and b.startswith("H"):
            hydrogen_neighbors[a].append(b)

        elif a.startswith("H") and b.startswith("C"):
            hydrogen_neighbors[b].append(a)

    for carbon, hydrogens in hydrogen_neighbors.items():

        center = positions[carbon]

        neighbors = carbon_neighbors[carbon]

        directions = [
            normalize(sub(positions[n], center))
            for n in neighbors
        ]

        hydrogen_directions = []

        if len(directions) == 1:

            axis = directions[0]

            reference = (0, 0, 1)

            if abs(dot(axis, reference)) > 0.9:
                reference = (0, 1, 0)

            u = normalize(cross(axis, reference))
            v = normalize(cross(axis, u))

            for i in range(len(hydrogens)):
                phi = 2 * math.pi * i / 3

                direction = add(
                    mul(axis, -1 / 3),
                    mul(
                        add(
                            mul(u, math.cos(phi)),
                            mul(v, math.sin(phi)),
                        ),
                        math.sqrt(8 / 9),
                    ),
                )

                hydrogen_directions.append(normalize(direction))

        elif len(directions) == 2:

            a, b = directions

            middle = normalize(add(a, b))
            normal = normalize(cross(a, b))

            cosine = dot(middle, a)

            alpha = -1 / (3 * cosine)
            beta = math.sqrt(max(0, 1 - alpha ** 2))

            hydrogen_directions = [
                add(mul(middle, alpha), mul(normal, beta)),
                add(mul(middle, alpha), mul(normal, -beta)),
            ]

        elif len(directions) == 0:

            hydrogen_directions = [
                normalize((1, 1, 1)),
                normalize((1, -1, -1)),
                normalize((-1, 1, -1)),
                normalize((-1, -1, 1)),
            ]

        for hydrogen, direction in zip(
            hydrogens, hydrogen_directions
        ):
            positions[hydrogen] = add(
                center,
                mul(direction, BOND_LENGTHS[("C", "H", 1)])
            )

    return positions