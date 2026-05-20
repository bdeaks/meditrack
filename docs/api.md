# MediTrack API Reference

## `meditrack.models`

### `Drug`
```python
@dataclass
class Drug:
    name: str
    dosage: str
    form: str
    atc_code: str
```

### `StockItem`
```python
@dataclass
class StockItem:
    drug_name: str
    dosage: str
    lot: str
    quantity: int
    expiry_date: date
    structure: str
```

Properties:
- `days_until_expiry` → `int`
- `is_expired` → `bool`
- `is_expiring_soon(threshold=30)` → `bool`
- `is_low_stock(threshold=50)` → `bool`
- `value()` → `float` (EUR estimation)

### `Structure`
```python
@dataclass
class Structure:
    name: str
    type: str
    city: str
    needs: list[str]
```

### `Alert`
```python
@dataclass
class Alert:
    item: StockItem
    alert_type: str  # expiring | expired | low_stock
    message: str
    severity: str  # info | warning | critical
```

### `Donation`
```python
@dataclass
class Donation:
    from_structure: str
    to_structure: str
    drug_name: str
    dosage: str
    quantity: int
    date: date
    reference: str
```

## `meditrack.inventory`

| Function | Returns |
|----------|---------|
| `get_inventory_summary()` | `list[dict]` |
| `get_structure_inventory(name)` | `list[dict]` |
| `compute_optimization()` | `list[dict]` |

## `meditrack.alerts`

| Function | Returns |
|----------|---------|
| `get_all_alerts(expiry_threshold=30, low_stock_threshold=50)` | `list[Alert]` |
| `generate_report()` | `dict` |

## `meditrack.cli`

| Function | Description |
|----------|-------------|
| `main()` | Entry point for the CLI |
