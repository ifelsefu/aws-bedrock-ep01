# AWS Bedrock — Épisode 1 (`ifelsefu.io`)

> **English note:** This repository contains ready-to-use Python (`boto3`), Terraform, and AWS CDK v2 templates accompanying Episode 1 of the [ifelsefu](https://youtube.com/@ifelsefu) AWS Bedrock tutorial series. Region defaults to `ca-central-1` (Montréal) **as an example** — adapt it to your own region, compliance requirements, and Bedrock model availability.

Bienvenue dans le dépôt officiel de l'**Épisode 1 : Passer de zéro à ton premier appel AWS Bedrock** sur [ifelsefu.io](https://ifelsefu.io) et [youtube.com/@ifelsefu](https://youtube.com/@ifelsefu).

Ce dépôt te fournit tout ce qu'il faut pour démarrer proprement et en sécurité :
- **Scripts Python (`boto3`)** utilisant l'API unifiée `converse()` et `converse_stream()`, plus un comparateur de modèles.
- **Templates Infrastructure-as-Code** au choix : **Terraform** (`terraform/`) ou **AWS CDK v2 Python** (`cdk/`), configurés selon le principe du **moindre privilège IAM** et avec une **alerte AWS Budgets (5 $ USD/mois)**.
- **Un guide des coûts** (`COSTS.md`) et **un script de nettoyage** (`cleanup.sh`) pour ne laisser aucune ressource derrière toi.

---

## Région AWS : `ca-central-1` (Montréal) comme exemple à adapter

Dans cet épisode, tous les templates utilisent **`ca-central-1` (Canada Central — Montréal) comme exemple** :
- **À adapter selon ton contexte et ta région** : choisis la région AWS la plus proche de tes utilisateurs (`eu-west-3` Paris, `us-east-1`, `ca-central-1`, etc.), en tenant compte de tes exigences réglementaires et de la disponibilité des modèles Bedrock.
- **Pourquoi cet exemple au Québec ?** Faible latence depuis l'Est du Canada et **résidence des données au Canada**, un point clé pour les organisations soumises à la **Loi 25**.
- Modifie simplement `AWS_REGION` dans `python/.env`, `aws_region` dans `terraform/variables.tf` ou le contexte `aws_region` dans `cdk/cdk.json`.

---

## Structure du dépôt

```text
aws-bedrock-ep01/
├── python/
│   ├── 01_converse_basic.py      # Premier appel avec converse() + tokens et coût estimé
│   ├── 02_converse_stream.py     # Réponse en streaming temps réel avec converse_stream()
│   ├── 03_compare_models.py      # Comparaison Nova Micro vs Nova Lite vs Claude Haiku
│   ├── tests/test_examples.py    # Tests unitaires (unittest.mock, sans accès AWS requis)
│   ├── requirements.txt
│   └── .env.example
├── terraform/                    # IAM moindre privilège + alerte AWS Budgets (Terraform)
├── cdk/                          # Même infrastructure en AWS CDK v2 (Python)
├── COSTS.md                      # Estimation indicative des coûts Free Tier & Bedrock
├── cleanup.sh                    # Script de suppression propre (--terraform ou --cdk)
└── LICENSE                       # MIT
```

---

## Prérequis

1. Un **compte AWS** (Free Tier disponible sur `aws.amazon.com/free`) — **n'utilise jamais le compte root pour coder**.
2. **AWS CLI v2** configuré (`aws configure`) avec un profil administratif temporaire pour déployer l'IaC, puis le profil IAM moindre privilège créé pour tes scripts.
3. **Python 3.10+**.
4. Au choix : **Terraform >= 1.6** ou **AWS CDK v2** (`npm install -g aws-cdk`).
5. Accès aux modèles activé dans **Amazon Bedrock → Model catalog / Model access** dans la région `ca-central-1`.

---

## Démarrage rapide — Infrastructure (au choix)

### Option A : Terraform

```bash
cd terraform
terraform init
terraform plan -var="budget_alert_email=ton-email@exemple.com"
terraform apply -var="budget_alert_email=ton-email@exemple.com"
```

Consulte [`terraform/README.md`](terraform/README.md) pour tous les paramètres.

### Option B : AWS CDK v2 (Python)

```bash
cd cdk
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cdk bootstrap aws://ACCOUNT_ID/ca-central-1
cdk deploy -c budget_alert_email=ton-email@exemple.com
```

Consulte [`cdk/README.md`](cdk/README.md) pour les détails.

---

## Exécuter les démonstrations Python

```bash
cd python
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Modifie .env au besoin (AWS_REGION, BEDROCK_MODEL_ID, AWS_PROFILE)

python3 01_converse_basic.py
python3 02_converse_stream.py
python3 03_compare_models.py
```

### Lancer les tests unitaires (hors ligne, 0 $)

```bash
cd python
python3 -m unittest discover -s tests -v
```

---

## Estimation des coûts

- **Compte AWS Free Tier & IAM** : 0 $ USD.
- **AWS Budgets (alerte mensuelle)** : les 2 premiers budgets sont inclus gratuitement.
- **Amazon Bedrock** : facturation stricte à l'usage (au token). Pour suivre tout cet épisode (quelques dizaines d'appels de test), le coût total reste généralement **sous 0,05 $ USD**.

Voir le tableau détaillé dans [`COSTS.md`](COSTS.md).

---

## Nettoyage

Pour supprimer proprement les ressources créées par Terraform ou CDK :

```bash
chmod +x cleanup.sh
./cleanup.sh --terraform
# ou
./cleanup.sh --cdk
```

---

Fait avec passion par **Johnny Zi** — [ifelsefu.io](https://ifelsefu.io) | [YouTube @ifelsefu](https://youtube.com/@ifelsefu)
