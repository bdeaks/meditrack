"""CLI interface for MediTrack."""

import argparse
import sys
from datetime import date
from pathlib import Path

from . import __version__
from .models import Donation
from .inventory import get_inventory_summary, compute_optimization
from .alerts import get_all_alerts, generate_report


def _color(text: str, color_code: str) -> str:
    """Wrap text in ANSI color codes if terminal supports it."""
    if not sys.stdout.isatty():
        return text
    return f"{color_code}{text}\033[0m"


def red(text: str) -> str:
    return _color(text, "\033[91m")


def yellow(text: str) -> str:
    return _color(text, "\033[93m")


def green(text: str) -> str:
    return _color(text, "\033[92m")


def cyan(text: str) -> str:
    return _color(text, "\033[96m")


def bold(text: str) -> str:
    return _color(text, "\033[1m")


def cmd_inventory(args):
    """Display current inventory across all structures."""
    summary = get_inventory_summary()

    if not summary:
        print("No inventory data available.")
        return

    current_struct = ""
    for item in summary:
        if item["structure"] != current_struct:
            current_struct = item["structure"]
            print(f"\n{bold(cyan(f'🏪 {current_struct}'))}")

        status_color = {
            "OK": green,
            "LOW_STOCK": yellow,
            "EXPIRING": yellow,
            "EXPIRED": red,
        }.get(item["status"], str)

        status_tag = status_color(f"[{item['status']}]")

        print(f"  {item['drug']} {item['dosage']:12s} "
              f"× {item['quantity']:4d}  "
              f"lot {item['lot']:12s}  "
              f"exp: {item['expiry']} ({item['days_left']:3d}d)  "
              f"€{item['value_euro']:6.2f}  "
              f"{status_tag}")

    totals = {"structures": len(set(i["structure"] for i in summary)),
              "medications": sum(i["quantity"] for i in summary),
              "value": sum(i["value_euro"] for i in summary)}
    print(f"\n{bold('📊 Totals')}: {totals['structures']} structures, "
          f"{totals['medications']} medications, "
          f"€{totals['value']:.2f} estimated value")


def cmd_alerts(args):
    """Display all alerts."""
    alerts = get_all_alerts(
        expiry_threshold=getattr(args, 'expiry_threshold', 30),
        low_stock_threshold=getattr(args, 'low_stock_threshold', 50),
    )

    if not alerts:
        print(green("✅ No alerts! Everything looks good."))
        return

    print(f"\n{bold(red('⚠️  Alerts'))}: {len(alerts)} total\n")

    for alert in alerts:
        severity_color = {"critical": red, "warning": yellow, "info": cyan}.get(alert.severity, str)
        print(f"  {severity_color(f'[{alert.severity.upper():8s}]')} {alert.message}")

    critical_count = sum(1 for a in alerts if a.severity == "critical")
    warning_count = sum(1 for a in alerts if a.severity == "warning")
    print(f"\n  {red(f'{critical_count} critical')} / {yellow(f'{warning_count} warnings')}")


def cmd_optimize(args):
    """Display optimization suggestions."""
    suggestions = compute_optimization()

    if not suggestions:
        print(green("✅ No optimization suggestions — stock is well distributed."))
        return

    print(f"\n{bold(cyan('🔄 Redistribution Suggestions'))}\n")

    for s in suggestions:
        print(f"  {s['from']:30s} → {s['to']:30s}  "
              f"{s['drug']} {s['dosage']} × {s['quantity']}")
        print(f"  {'':30s}  {'':30s}  {yellow(s['reason'])}")
        print()


def cmd_donate(args):
    """Record a donation to another structure."""
    donation = Donation(
        from_structure="Pharmacie Solidaire Centrale",
        to_structure=args.to,
        drug_name=args.drug,
        dosage=args.dosage or "",
        quantity=args.qty,
        date=date.today(),
    )
    print(green(f"✅ Donation recorded: {donation.quantity} × {donation.drug_name} "
                f"→ {donation.to_structure}"))
    print(f"   Logged to local ledger (simulated).")
    print(f"   Reference: DON-{date.today().strftime('%Y%m%d')}-{donation.quantity}")


def cmd_report(args):
    """Generate and display a monthly report."""
    report = generate_report()

    print(f"\n{bold(cyan('📋 MediTrack Monthly Report'))}")
    print(f"   {bold('Date')}: {report['date']}")
    print(f"   {bold('Structures monitored')}: {report['structures']}")
    print()
    print(f"   {bold('📦 Stock Overview')}")
    print(f"     Total medications: {report['total_medications']}")
    total_val = report['total_value_euro']
    print(f"     Total estimated value: {green(f'€{total_val}')}")
    print()
    print(f"   {bold('⚠️  Alerts')}")
    expired = report['expired_count']
    wasted = report['wasted_value_euro']
    print(f"     {red(f'Expired items: {expired} (€{wasted} wasted)')}")
    near_exp = report['near_expiry_count']
    print(f"     {yellow(f'Nearing expiry: {near_exp} items')}")
    low_stk = report['low_stock_count']
    print(f"     {yellow(f'Low stock: {low_stk} items')}")
    print()
    print(f"   {bold('🤝 Donations this period')}: {report['donations_this_month']} units redistributed")
    print()
    print(f"   {bold('Inventory per structure')}:")
    for struct_name, qty in report.get("inventory_per_structure", {}).items():
        print(f"     {struct_name}: {qty} units")


def main():
    parser = argparse.ArgumentParser(
        prog="meditrack",
        description="MediTrack — CLI tool for medication stock tracking and optimization for solidarity pharmacies",
        epilog="Visit https://github.com/philhard/meditrack for more information.",
    )
    parser.add_argument("--version", action="version", version=f"MediTrack v{__version__}")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # inventory
    subparsers.add_parser("inventory", help="Display current inventory across all structures")

    # alerts
    alerts_parser = subparsers.add_parser("alerts", help="List all alerts (expiration, low stock)")
    alerts_parser.add_argument("--expiry-threshold", type=int, default=30,
                               help="Days threshold for expiry alerts (default: 30)")
    alerts_parser.add_argument("--low-stock-threshold", type=int, default=50,
                               help="Unit threshold for low stock alerts (default: 50)")

    # optimize
    subparsers.add_parser("optimize", help="Suggest drug redistributions between structures")

    # donate
    donate_parser = subparsers.add_parser("donate", help="Record a donation to another structure")
    donate_parser.add_argument("--to", required=True, help="Recipient structure name")
    donate_parser.add_argument("--drug", required=True, help="Drug name (e.g. Paracétamol 500mg)")
    donate_parser.add_argument("--dosage", help="Dosage information")
    donate_parser.add_argument("--qty", required=True, type=int, help="Quantity donated")

    # report
    subparsers.add_parser("report", help="Generate a monthly stock report")

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        return

    commands = {
        "inventory": cmd_inventory,
        "alerts": cmd_alerts,
        "optimize": cmd_optimize,
        "donate": cmd_donate,
        "report": cmd_report,
    }

    commands[args.command](args)


if __name__ == "__main__":
    main()
