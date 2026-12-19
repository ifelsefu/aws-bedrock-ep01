# Estimation des coûts — AWS Bedrock Épisode 1

> **Avertissement :** Les tarifs ci-dessous sont des **ordres de grandeur indicatifs** (en USD, à la demande) pour t'aider à estimer le coût des exercices. Les prix AWS évoluent et peuvent varier selon la région (`ca-central-1` vs `us-east-1`). Réfère-toi toujours à la [page officielle des tarifs Amazon Bedrock](https://aws.amazon.com/bedrock/pricing/).

## 1. Infrastructure créée par les templates

| Ressource | Coût mensuel estimé | Remarque |
| :--- | :--- | :--- |
| Compte AWS (Free Tier) | **0,00 $** | Carte requise uniquement pour la validation d'identité |
| Utilisateur / Rôle / Politique IAM | **0,00 $** | IAM est inclus sans frais supplémentaires |
| Alerte AWS Budgets (seuil 5 $) | **0,00 $** | Les 2 premiers budgets sont gratuits sur un compte AWS |

## 2. Appels Amazon Bedrock (paiement au token)

Amazon Bedrock n'est pas facturé à l'heure en mode *On-Demand* : tu paies uniquement les tokens envoyés (*input*) et générés (*output*).

| Modèle | ID Bedrock (exemple) | Ordre de grandeur Input (par 1M tokens) | Ordre de grandeur Output (par 1M tokens) | Usage recommandé |
| :--- | :--- | :--- | :--- | :--- |
| **Amazon Nova Micro** | `amazon.nova-micro-v1:0` | ~0,035 $ – 0,04 $ | ~0,14 $ – 0,16 $ | Classification, extraction rapide, ultra-économique |
| **Amazon Nova Lite** | `amazon.nova-lite-v1:0` | ~0,06 $ – 0,07 $ | ~0,24 $ – 0,28 $ | Bon équilibre coût/qualité, idéal pour débuter |
| **Claude 3.5 Haiku** | `anthropic.claude-3-5-haiku-20241022-v1:0` | ~0,80 $ – 1,00 $ | ~4,00 $ – 5,00 $ | Raisonnement soigné, code et rédaction en français |

## 3. Combien coûte de suivre cet épisode ?

Un appel typique de démonstration (~150 tokens en entrée, ~250 tokens en sortie) coûte :
- Avec **Amazon Nova Micro** : **~0,00004 $** (moins d'un centième de cent !)
- Avec **Amazon Nova Lite** : **~0,00007 $**
- Avec **Claude Haiku** : **~0,0012 $**

Même en exécutant les 3 scripts une vingtaine de fois, ta facture totale devrait rester **largement sous 0,05 $ USD**.

## 4. Bonnes pratiques anti-surprise

1. **Active l'alerte AWS Budgets à 5 $ USD** (incluse dans `terraform/` et `cdk/`).
2. **Fixe toujours `maxTokens`** dans `inferenceConfig` (ex. `512`) pour borner la sortie.
3. **Utilise IAM moindre privilège** limité aux modèles que tu autorises explicitement.
4. **Exécute `./cleanup.sh`** lorsque tu as terminé tes tests.
