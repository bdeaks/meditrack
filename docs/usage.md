# MediTrack – Guide d'utilisation

## Installation

```bash
pip install meditrack
```

Ou en mode développement :

```bash
git clone https://github.com/philhard/meditrack.git
cd meditrack
pip install -e .
```

## Commandes

### `meditrack inventory`

Affiche l'état des stocks pour toutes les structures suivies.

```
$ meditrack inventory

🏪 Pharmacie Solidaire Centrale
  Paracétamol 500mg      ×  340  lot PCT-2024A    exp: 2027-03-15 (  0d)  €27.20  [OK]
  Paracétamol 500mg      ×  120  lot PCT-2024B    exp: 2026-06-20 (  0d)   €9.60  [OK]
  Amoxicilline 500mg     ×   80  lot AMX-3042     exp: 2025-12-01 (  0d)  €20.00  [OK]
  ...

📊 Totals: 3 structures, 1850 medications, €447.50 estimated value
```

### `meditrack alerts`

Liste toutes les alertes actives.

```
$ meditrack alerts

⚠️  Alerts: 4 total

  [CRITICAL ] EXPIRED: Paracétamol 500mg (lot PCT-2024E) at Médecins du Monde - Marseille — expired on 2026-05-01
  [WARNING  ] EXPIRING: Paracétamol 500mg (lot PCT-2023D) at Restos du Cœur - Paris 13 — expires in 10 days
  [WARNING  ] LOW STOCK: Salbutamol 100µg at Médecins du Monde - Marseille — only 5 units remaining

  1 critical / 2 warnings
```

Options :
- `--expiry-threshold` : seuil en jours pour les alertes de péremption (défaut : 30)
- `--low-stock-threshold` : seuil en unités pour les alertes de stock bas (défaut : 50)

### `meditrack optimize`

Propose des redistributions entre structures.

```
$ meditrack optimize

🔄 Redistribution Suggestions

  Pharmacie Solidaire Centrale       → Restos du Cœur - Paris 13
                                       Paracétamol 500mg × 40
                                       Pharmacie Solidaire Centrale a un surplus; Restos du Cœur a exprimé un besoin
```

### `meditrack donate`

Enregistre un don vers une autre structure.

```bash
meditrack donate --to "Restos du Cœur - Paris 13" --drug "Paracétamol 500mg" --qty 100
```

### `meditrack report`

Génère un rapport mensuel.

```
$ meditrack report

📋 MediTrack Monthly Report
   Date: 2026-06-01
   Structures monitored: 3

   📦 Stock Overview
     Total medications: 1850
     Total estimated value: €447.50

   ⚠️  Alerts
     Expired items: 1 (€0.00 wasted)
     Nearing expiry: 2 items
     Low stock: 3 items

   🤝 Donations this period: 150 units redistributed

   Inventory per structure:
     Pharmacie Solidaire Centrale: 285 units
     Restos du Cœur - Paris 13: 285 units
     Médecins du Monde - Marseille: 82 units
```

## Cas d'usage

### Association (Restos du Cœur, Croix-Rouge)
- Suivi des dons reçus et distribués
- Alertes automatiques sur les médicaments proches de la péremption
- Suggestions de dons vers d'autres associations

### Pharmacie solidaire
- Gestion centralisée des lots et des dates de péremption
- Optimisation des surplus vers les structures qui en ont besoin
- Rapport mensuel pour la comptabilité

### Collectivité / CCAS
- Suivi des stocks pour les distributions locales
- Coordination inter-structures
- Réduction du gaspillage médicamenteux

## Développement

```bash
# Installer en mode dev
pip install -e ".[dev]"

# Lancer les tests
pytest tests/

# Formatage
black meditrack/ tests/
ruff check meditrack/ tests/
```
