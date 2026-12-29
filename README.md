# Serveur MCP et agent outillé

Un serveur MCP expose une base de commandes fictive ; un agent découvre les outils et les appelle.

## Fonctionnalités

- Serveur MCP avec deux outils typés
- Function calling avec un LLM (facultatif)
- Base en lecture seule, requêtes paramétrées, liste blanche d'outils

## Lancer le projet

```bash
python -m venv .venv && source .venv/bin/activate   # Windows : .venv\Scripts\activate
pip install -r requirements.txt
pytest -q
python agent.py "Statut de la commande 1002 ?"
```

## Limites

L'agent de démonstration se connecte au serveur en mémoire ; sans clé API, le choix de l'outil suit des règles.
