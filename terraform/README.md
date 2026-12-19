# Template Terraform — AWS Bedrock Épisode 1

Ce dossier déploie :
1. Une **politique IAM moindre privilège** autorisant uniquement `bedrock:InvokeModel` et `bedrock:InvokeModelWithResponseStream` sur les modèles spécifiés dans `ca-central-1`.
2. Un **utilisateur IAM dédié** (`ifelsefu-bedrock-ep01-dev`) auquel cette politique est attachée.
3. Une **alerte AWS Budgets mensuelle** (par défaut **5 $ USD**, alertes à 80 % réel et 100 % prévu) si `budget_alert_email` est fourni.

## Déploiement

```bash
terraform init
terraform plan -var="budget_alert_email=ton-email@exemple.com"
terraform apply -var="budget_alert_email=ton-email@exemple.com"
```

> **Sécurité :** Pour obtenir des clés d'accès pour l'utilisateur `ifelsefu-bedrock-ep01-dev`, crée-les depuis la console IAM (ou utilise IAM Identity Center / SSO) plutôt que de les stocker dans le `terraform.tfstate`.

## Suppression

```bash
terraform destroy -var="budget_alert_email=ton-email@exemple.com"
```
