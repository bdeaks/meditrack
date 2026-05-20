"""Alert generation module for MediTrack."""

from datetime import date
from collections import defaultdict
from .models import StockItem, Alert, load_sample_data, load_inventory, load_structures


def get_all_alerts(expiry_threshold: int = 30, low_stock_threshold: int = 50) -> list[Alert]:
    """Generate all alerts from current inventory data."""
    data = load_sample_data()
    items = load_inventory(data)
    structures = {s.name: s for s in load_structures(data)}

    alerts: list[Alert] = []

    for item in items:
        # Expired items
        if item.is_expired:
            alerts.append(Alert(
                item=item,
                alert_type="expired",
                message=f"EXPIRED: {item.drug_name} {item.dosage} (lot {item.lot}) "
                        f"at {item.structure} — expired on {item.expiry_date}",
                severity="critical",
            ))
        # Expiring soon
        elif item.is_expiring_soon(expiry_threshold):
            alerts.append(Alert(
                item=item,
                alert_type="expiring",
                message=f"EXPIRING: {item.drug_name} {item.dosage} (lot {item.lot}) "
                        f"at {item.structure} — expires in {item.days_until_expiry} days ({item.expiry_date})",
                severity="warning",
            ))
        # Low stock
        if not item.is_expired and item.is_low_stock(low_stock_threshold):
            alerts.append(Alert(
                item=item,
                alert_type="low_stock",
                message=f"LOW STOCK: {item.drug_name} {item.dosage} at {item.structure} "
                        f"— only {item.quantity} units remaining",
                severity="warning",
            ))

    # Sort by severity (critical first, then warning, then info)
    severity_order = {"critical": 0, "warning": 1, "info": 2}
    alerts.sort(key=lambda a: (severity_order.get(a.severity, 3), a.message))
    return alerts


def generate_report() -> dict:
    """Generate a monthly-style report with stats."""
    data = load_sample_data()
    items = load_inventory(data)
    structures = load_structures(data)

    total_medications = sum(item.quantity for item in items)
    total_value = sum(item.value() for item in items)
    expired_items = [i for i in items if i.is_expired]
    wasted_value = sum(i.value() for i in expired_items)
    near_expiry = [i for i in items if i.is_expiring_soon()]
    low_stock = [i for i in items if i.is_low_stock()]

    # Donations this month
    donations = data.get("donations", [])
    total_donated_units = sum(d["quantity"] for d in donations)

    # Inventory per structure
    by_structure = defaultdict(int)
    for item in items:
        by_structure[item.structure] += item.quantity

    report = {
        "date": str(date.today()),
        "structures": len(structures),
        "total_medications": total_medications,
        "total_value_euro": round(total_value, 2),
        "expired_count": len(expired_items),
        "wasted_value_euro": round(wasted_value, 2),
        "near_expiry_count": len(near_expiry),
        "low_stock_count": len(low_stock),
        "donations_this_month": total_donated_units,
        "inventory_per_structure": dict(by_structure),
    }

    return report
