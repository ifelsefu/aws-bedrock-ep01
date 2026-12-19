# Template AWS CDK v2 (Python) — AWS Bedrock Épisode 1

Ce dossier déploie la même infrastructure moindre privilège que le template Terraform, en **Python avec AWS CDK v2** :
- Politique IAM managée restreinte à `bedrock:InvokeModel` et `bedrock:InvokeModelWithResponseStream` sur les modèles choisis (exemple : `ca-central-1` Montréal, à adapter selon ton contexte via `-c aws_region=...`).
- Utilisateur IAM dédié (`ifelsefu-bedrock-ep01-cdk-dev`).
- Alerte AWS Budgets mensuelle optionnelle (5 $ USD par défaut).

## Déploiement

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Une seule fois par compte/région :
cdk bootstrap aws://ACCOUNT_ID/ca-central-1

# Déploiement avec alerte budget par courriel :
cdk deploy -c budget_alert_email=ton-email@exemple.com
```

## Suppression

```bash
cdk destroy
```
