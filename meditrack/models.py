"""Data models for MediTrack."""

from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from typing import Optional
import json
import random
from pathlib import Path


@dataclass
class Drug:
    """A medication product."""
    name: str
    dosage: str
    form: str  # tablet, capsule, solution, injectable, cream
    atc_code: str  # Anatomical Therapeutic Chemical code

    def display_name(self) -> str:
        return f"{self.name} {self.dosage}"


@dataclass
class StockItem:
    """A specific lot of a drug at a structure."""
    drug_name: str
    dosage: str
    lot: str
    quantity: int
    expiry_date: date
    structure: str

    @property
    def days_until_expiry(self) -> int:
        return (self.expiry_date - date.today()).days

    @property
    def is_expired(self) -> bool:
        return self.days_until_expiry <= 0

    def is_expiring_soon(self, threshold: int = 30) -> bool:
        return 0 < self.days_until_expiry <= threshold

    def is_low_stock(self, threshold: int = 50) -> bool:
        return 0 < self.quantity <= threshold

    def value(self) -> float:
        """Estimated value in EUR based on typical retail price."""
        prices = {
            "Paracétamol": 0.08,
            "Amoxicilline": 0.25,
            "Salbutamol": 1.20,
            "Oméprazole": 0.35,
            "Lévothyroxine": 0.18,
        }
        base_price = prices.get(self.drug_name, 0.10)
        return round(self.quantity * base_price, 2)


@dataclass
class Structure:
    """A pharmacy or distribution point."""
    name: str
    type: str  # pharmacie_solidaire, association, centre_de_soins
    city: str
    needs: list[str] = field(default_factory=list)  # drugs they're looking for


@dataclass
class Alert:
    """An actionable alert about a stock item."""
    item: StockItem
    alert_type: str  # expiring, expired, low_stock
    message: str
    severity: str  # info, warning, critical


@dataclass
class Donation:
    """Record of a donation between structures."""
    from_structure: str
    to_structure: str
    drug_name: str
    dosage: str
    quantity: int
    date: date
    reference: str = ""


def load_sample_data() -> dict:
    """Load sample data from the bundled JSON file."""
    data_path = Path(__file__).parent / "data" / "sample_data.json"
    with open(data_path) as f:
        return json.load(f)


def load_structures(data: dict) -> list[Structure]:
    return [Structure(**s) for s in data["structures"]]


def load_inventory(data: dict) -> list[StockItem]:
    items = []
    for s in data["inventory"]:
        for item_data in s["items"]:
            items.append(StockItem(
                drug_name=item_data["drug_name"],
                dosage=item_data["dosage"],
                lot=item_data.get("lot", f"LOT-{random.randint(1000,9999)}"),
                quantity=item_data["quantity"],
                expiry_date=datetime.strptime(item_data["expiry_date"], "%Y-%m-%d").date(),
                structure=s["structure"],
            ))
    return items


def load_donations(data: dict) -> list[Donation]:
    return [Donation(**d) for d in data.get("donations", [])]
