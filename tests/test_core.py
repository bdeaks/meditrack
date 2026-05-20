"""Tests for MediTrack core modules."""

from pathlib import Path
from datetime import date, timedelta

from meditrack.models import (
    StockItem, Drug, Structure, Donation, Alert,
    load_sample_data, load_inventory, load_structures,
)
from meditrack.inventory import get_inventory_summary, compute_optimization, _status_label
from meditrack.alerts import get_all_alerts, generate_report


# ─── Fixtures ────────────────────────────────────────────────────────────────

def make_item(**kwargs) -> StockItem:
    defaults = {
        "drug_name": "Paracétamol",
        "dosage": "500mg",
        "lot": "LOT-1234",
        "quantity": 100,
        "expiry_date": date.today() + timedelta(days=180),
        "structure": "Test Pharmacy",
    }
    defaults.update(kwargs)
    return StockItem(**defaults)


# ─── Model Tests ─────────────────────────────────────────────────────────────

class TestStockItem:
    def test_days_until_expiry(self):
        item = make_item(expiry_date=date.today() + timedelta(days=30))
        assert item.days_until_expiry == 30

    def test_is_expired(self):
        item = make_item(expiry_date=date.today() - timedelta(days=1))
        assert item.is_expired is True

    def test_not_expired(self):
        item = make_item(expiry_date=date.today() + timedelta(days=1))
        assert item.is_expired is False

    def test_is_expiring_soon(self):
        item = make_item(expiry_date=date.today() + timedelta(days=15))
        assert item.is_expiring_soon() is True

    def test_not_expiring_soon(self):
        item = make_item(expiry_date=date.today() + timedelta(days=60))
        assert item.is_expiring_soon() is False

    def test_is_low_stock(self):
        item = make_item(quantity=30)
        assert item.is_low_stock() is True
        assert item.is_low_stock(threshold=100) is True

    def test_not_low_stock(self):
        item = make_item(quantity=200)
        assert item.is_low_stock() is False

    def test_value_paracetamol(self):
        item = make_item(drug_name="Paracétamol", quantity=100)
        assert item.value() == 8.00  # 100 × 0.08

    def test_value_zero_quantity(self):
        item = make_item(quantity=0)
        assert item.value() == 0.0

    def test_value_unknown_drug(self):
        item = make_item(drug_name="Médicament Inconnu", quantity=50)
        assert item.value() == 5.00  # falls back to 0.10


class TestStructure:
    def test_creation(self):
        s = Structure(name="Test", type="association", city="Lyon", needs=["Paracétamol"])
        assert s.name == "Test"
        assert "Paracétamol" in s.needs


class TestDonation:
    def test_creation(self):
        d = Donation(
            from_structure="A", to_structure="B",
            drug_name="Paracétamol", dosage="500mg",
            quantity=50, date=date.today(),
        )
        assert d.quantity == 50


# ─── Alert Tests ─────────────────────────────────────────────────────────────

class TestAlert:
    def test_expired_alert_generated(self):
        item = make_item(expiry_date=date.today() - timedelta(days=1))
        alert = Alert(item=item, alert_type="expired",
                      message="EXPIRED", severity="critical")
        assert alert.severity == "critical"
        assert alert.alert_type == "expired"

    def test_expiring_soon_alert(self):
        item = make_item(expiry_date=date.today() + timedelta(days=10))
        alert = Alert(item=item, alert_type="expiring",
                      message="EXPIRING", severity="warning")
        assert alert.severity == "warning"


# ─── Integration Tests (with sample data) ────────────────────────────────────

class TestSampleDataLoading:
    def test_load_sample_data(self):
        data = load_sample_data()
        assert "structures" in data
        assert "inventory" in data
        assert len(data["structures"]) == 3
        assert len(data["inventory"]) == 3

    def test_load_structures(self):
        data = load_sample_data()
        structures = load_structures(data)
        assert len(structures) == 3
        names = [s.name for s in structures]
        assert "Pharmacie Solidaire Centrale" in names
        assert "Restos du Cœur - Paris 13" in names

    def test_load_inventory(self):
        data = load_sample_data()
        items = load_inventory(data)
        assert len(items) > 0
        assert all(isinstance(i, StockItem) for i in items)
        # Check all structures appear
        structs = {i.structure for i in items}
        assert "Pharmacie Solidaire Centrale" in structs


class TestInventorySummary:
    def test_get_summary(self):
        summary = get_inventory_summary()
        assert len(summary) > 0
        keys = {"structure", "drug", "quantity", "status", "value_euro"}
        for entry in summary:
            assert keys.issubset(entry.keys())

    def test_status_labels(self):
        summary = get_inventory_summary()
        for entry in summary:
            assert entry["status"] in ("OK", "LOW_STOCK", "EXPIRING", "EXPIRED")

    def test_value_positive(self):
        summary = get_inventory_summary()
        for entry in summary:
            assert entry["value_euro"] >= 0


class TestOptimization:
    def test_optimization_returns_list(self):
        suggestions = compute_optimization()
        assert isinstance(suggestions, list)

    def test_suggestion_keys(self):
        suggestions = compute_optimization()
        if suggestions:
            required = {"from", "to", "drug", "dosage", "quantity", "reason"}
            for s in suggestions:
                assert required.issubset(s.keys())

    def test_different_structures(self):
        suggestions = compute_optimization()
        for s in suggestions:
            assert s["from"] != s["to"]


class TestAlertsIntegration:
    def test_alerts_generated(self):
        alerts = get_all_alerts()
        assert isinstance(alerts, list)

    def test_alert_types(self):
        alerts = get_all_alerts()
        for alert in alerts:
            assert alert.alert_type in ("expiring", "expired", "low_stock")

    def test_severity_order(self):
        alerts = get_all_alerts()
        if len(alerts) >= 2:
            severities = [a.severity for a in alerts]
            # critical should come before warning
            crit_idx = [i for i, s in enumerate(severities) if s == "critical"]
            warn_idx = [i for i, s in enumerate(severities) if s == "warning"]
            if crit_idx and warn_idx:
                assert max(crit_idx) < min(warn_idx), \
                    "Critical alerts should appear before warnings"


class TestReport:
    def test_report_structure(self):
        report = generate_report()
        required = {"date", "structures", "total_medications", "total_value_euro",
                     "expired_count", "wasted_value_euro", "low_stock_count",
                     "donations_this_month"}
        assert required.issubset(report.keys())

    def test_report_value_positive(self):
        report = generate_report()
        assert report["total_value_euro"] >= 0
        assert report["total_medications"] > 0
