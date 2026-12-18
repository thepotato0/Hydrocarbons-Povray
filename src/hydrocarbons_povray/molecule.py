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

#print(generate_bonds({"Carbon": 2, "Hydrogen": 4}))
