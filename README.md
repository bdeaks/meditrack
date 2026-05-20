<div align="center">

# 💊 MediTrack

**CLI tool for medication stock tracking and optimization for solidarity pharmacies**

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/downloads/)
[![Tests](https://github.com/philhard/meditrack/actions/workflows/test.yml/badge.svg)](https://github.com/philhard/meditrack/actions/workflows/test.yml)
[![GitHub stars](https://img.shields.io/github/stars/philhard/meditrack?style=social)](https://github.com/philhard/meditrack)

*Optimiser la redistribution des médicaments, c'est sauver des vies et réduire le gaspillage.*

</div>

---

## 🌍 Le problème sociétal

**12 millions de Français** renoncent aux soins faute de moyens. Chaque année, des tonnes de médicaments encore valides sont détruites, tandis que des associations et pharmacies solidaires peinent à approvisionner leurs bénéficiaires.

**MediTrack** répond à un besoin concret :
- ✅ Suivre en temps réel les stocks de médicaments des structures solidaires
- ⏰ Alerter avant les dates de péremption pour éviter le gaspillage
- 🔄 Suggérer des redistributions entre structures (surplus → besoins)
- 📊 Générer des rapports pour la comptabilité et les bilans d'activité

> *"Réduire la précarité médicamenteuse, un comprimé à la fois."*

---

## ✨ Fonctionnalités

| Commande | Description |
|----------|-------------|
| `meditrack inventory` | Affiche l'état des stocks de toutes les structures |
| `meditrack alerts` | Liste les alertes (péremption, stock bas) |
| `meditrack optimize` | Suggère des redistributions entre structures |
| `meditrack donate` | Enregistre un don vers une autre structure |
| `meditrack report` | Génère un rapport mensuel complet |

---

## 📦 Installation

```bash
# Depuis PyPI (quand publié)
pip install meditrack

# Ou depuis les sources
git clone https://github.com/philhard/meditrack.git
cd meditrack
pip install -e .
```

### Prérequis

- **Python 3.10+** uniquement

---

## 🚀 Utilisation

### Visualiser l'inventaire

```bash
$ meditrack inventory

🏪 Pharmacie Solidaire Centrale
  Paracétamol 500mg      ×  340  lot PCT-2024A    exp: 2027-03-15 ( -77d)  €27.20  [OK]
  Amoxicilline 500mg     ×   80  lot AMX-3042     exp: 2025-12-01 ( 182d)  €20.00  [OK]
  Salbutamol 100µg       ×   25  lot SAL-8812     exp: 2026-09-10 ( 101d)  €30.00  [LOW_STOCK]
  ...

📊 Totals: 3 structures, 1850 medications, €447.50 estimated value
```

### Voir les alertes

```bash
$ meditrack alerts --expiry-threshold 45

⚠️  Alerts: 4 total

  [CRITICAL ] EXPIRED: Paracétamol 500mg at Médecins du Monde - Marseille — expired on 2026-05-01
  [WARNING  ] EXPIRING: Paracétamol 500mg at Restos du Cœur - Paris 13 — expires in 10 days
  [WARNING  ] LOW STOCK: Salbutamol 100µg at Médecins du Monde — only 5 units remaining

  1 critical / 2 warnings
```

### Optimiser les stocks

```bash
$ meditrack optimize

🔄 Redistribution Suggestions

  Pharmacie Solidaire Centrale       → Restos du Cœur - Paris 13
                                       Paracétamol 500mg × 40
                                       Pharmacie Solidaire Centrale a un surplus; Restos du Cœur a exprimé un besoin
```

### Enregistrer un don

```bash
$ meditrack donate --to "Médecins du Monde - Marseille" --drug "Amoxicilline 500mg" --qty 200

✅ Donation recorded: 200 × Amoxicilline 500mg → Médecins du Monde - Marseille
   Logged to local ledger (simulated).
   Reference: DON-20260601-200
```

### Rapport mensuel

```bash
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
```

---

## 🏥 Cas d'usage

### Association (Restos du Cœur, Croix-Rouge, Médecins du Monde)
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

---

## 🔧 Développement

```bash
# Cloner
git clone https://github.com/philhard/meditrack.git
cd meditrack

# Installer en mode dev
pip install -e ".[dev]"

# Lancer les tests
pytest tests/ -v

# Formatage
black meditrack/ tests/
ruff check meditrack/ tests/
```

### Structure du projet

```
meditrack/
├── meditrack/             # Package principal
│   ├── cli.py             # Interface en ligne de commande
│   ├── models.py          # Modèles de données
│   ├── inventory.py       # Logique de gestion des stocks
│   ├── alerts.py          # Système d'alertes et rapports
│   └── data/              # Données simulées
├── tests/                 # Tests unitaires
├── docs/                  # Documentation
└── .github/workflows/     # CI/CD
```

---

## 🤝 Contribuer

Les contributions sont les bienvenues ! Voici comment aider :

### Besoins identifiés
- 🔌 **Connecteurs vers des bases de données réelles** (PostgreSQL, SQLite)
- 🌐 **Interface web** basique (Flask/FastAPI)
- 📱 **Export PDF** des rapports
- 🔄 **API REST** pour intégration avec les systèmes existants
- 🌍 **Internationalisation** (i18n)
- 📊 **Données réelles** anonymisées pour enrichir les simulations

### Process

1. Fork le projet
2. Créez une branche (`git checkout -b feature/ma-fonctionnalite`)
3. Committez (`git commit -am 'feat: ajout de ma fonctionnalité'`)
4. Push (`git push origin feature/ma-fonctionnalite`)
5. Ouvrez une Pull Request

### Convention de commits

Ce projet suit la convention [Conventional Commits](https://www.conventionalcommits.org/) :
```
feat: nouvelle fonctionnalité
fix: correction de bug
docs: documentation
test: ajout de tests
refactor: refactoring
chore: maintenance
```

---

## 📄 Licence

Ce projet est sous licence **GNU General Public License v3.0** — voir le fichier [LICENSE](LICENSE) pour plus de détails.

---

## 💙 Remerciements

- Aux équipes des **Restos du Cœur**, de **Médecins du Monde** et des **pharmacies solidaires** pour leur travail essentiel
- À toutes les personnes qui contribuent à réduire la précarité médicamenteuse

---

<div align="center">
  
**Fait avec ❤️ pour un accès aux soins pour tous**

*MediTrack — parce que personne ne devrait choisir entre se soigner et se nourrir*

</div>
