"""Inventory management logic for MediTrack."""

from datetime import date
from collections import defaultdict
from .models import StockItem, Structure, load_sample_data, load_inventory, load_structures


def get_inventory_summary() -> list[dict]:
    """Return a summary of current inventory grouped by structure."""
    data = load_sample_data()
    items = load_inventory(data)
    structures = {s.name: s for s in load_structures(data)}

    summary = []
    for item in items:
        struct = structures.get(item.structure, item.structure)
        summary.append({
            "structure": item.structure,
            "drug": item.drug_name,
            "dosage": item.dosage,
            "lot": item.lot,
            "quantity": item.quantity,
            "expiry": str(item.expiry_date),
            "days_left": item.days_until_expiry,
            "status": _status_label(item),
            "value_euro": item.value(),
        })
    return summary


def get_structure_inventory(structure_name: str) -> list[dict]:
    """Return inventory for a specific structure."""
    return [s for s in get_inventory_summary() if s["structure"] == structure_name]


def _status_label(item: StockItem) -> str:
    if item.is_expired:
        return "EXPIRED"
    if item.is_expiring_soon():
        return "EXPIRING"
    if item.is_low_stock():
        return "LOW_STOCK"
    return "OK"


def compute_optimization() -> list[dict]:
    """Suggest redistributions between structures based on surplus/needs."""
    data = load_sample_data()
    items = load_inventory(data)
    structures = {s.name: s for s in load_structures(data)}

    # Group inventory by drug+dosage per structure
    by_structure = defaultdict(lambda: defaultdict(int))
    for item in items:
        if not item.is_expired:
            key = f"{item.drug_name}|{item.dosage}"
            by_structure[item.structure][key] += item.quantity

    # Collect needs per structure
    needs_by_structure: dict[str, list[str]] = {}
    for s in load_structures(data):
        needs_by_structure[s.name] = s.needs

    suggestions = []
    drug_names = set()
    for s_inv in by_structure.values():
        drug_names.update(s_inv.keys())

    for drug_key in drug_names:
        drug_name, dosage = drug_key.split("|")
        # Find structures with surplus (>200 units of this drug)
        surplus_structures = []
        for s_name, inv in by_structure.items():
            qty = inv.get(drug_key, 0)
            if qty > 200:
                surplus_structures.append((s_name, qty - 200))

        # Find structures that need this drug
        needing_structures = []
        for s_name, needs in needs_by_structure.items():
            if drug_name in needs:
                needed_qty = max(0, 100 - by_structure[s_name].get(drug_key, 0))
                if needed_qty > 0:
                    needing_structures.append((s_name, needed_qty))

        # Match surplus to needs
        for from_struct, surplus_qty in surplus_structures:
            for to_struct, needed_qty in needing_structures:
                if from_struct != to_struct:
                    qty = min(surplus_qty, needed_qty)
                    if qty > 20:
                        suggestions.append({
                            "from": from_struct,
                            "to": to_struct,
                            "drug": drug_name,
                            "dosage": dosage,
                            "quantity": qty,
                            "reason": f"{from_struct} has surplus stock; {to_struct} has expressed need",
                        })
                        break  # one suggestion per surplus-need pair

    return suggestions
