# Agent Madeleine

Prototype local d'assistant pour Madeleine Croûton, boulangère-pâtissière.
Il consulte dans Notion des données fictives de stocks et de catalogue.

## Installation et lancement

Prérequis : Python 3.14 ou supérieur et uv.

```bash
make install
```

Créer un fichier `.env` à partir de `.env.example`, puis renseigner la clé
Mistral, le fournisseur, le modèle, le jeton Notion et les identifiants des
sources de stock et de catalogue. Les champs `DATABASE_ID` identifient les
bases ; les champs `DATA_SOURCE_ID` identifient les sources à interroger.
Les bases doivent être accessibles à l'intégration Notion.

```bash
make run_cli
```

Saisir `/quit` pour terminer. Le CLI affiche les appels d'outils, leurs résultats
et les tokens de l'échange lorsque le fournisseur les renseigne. Cette commande
effectue de vrais appels au LLM et à Notion.

```bash
make run_notion_check
```

Le diagnostic vérifie l'authentification Notion et affiche tous les ingrédients
et tous les produits, sans appeler le LLM. Le jeton et les autres secrets
restent dans `.env`, ignoré
par Git ; `.env.example` contient uniquement des variables vides et des valeurs
de configuration non sensibles.

## Architecture actuelle

- `src/integrations/` : client Notion, requêtes paginées et conversion des fiches.
- `src/tools/` : fonctions métier exposées au modèle avec LangChain.
- `src/agent/` : modèle, prompt système, état et graphe LangGraph.
- `src/interfaces/` : conversation CLI et diagnostic Notion.

Le graphe alterne entre le modèle et `ToolNode` tant que le modèle demande des
outils. `InMemorySaver` conserve les messages pendant la session ; ils sont
perdus à l'arrêt du processus. Le client Notion est partagé par les outils et
fermé à la sortie du CLI, y compris en cas d'erreur.

## Pourquoi des outils ciblés et des listes complètes ?

| Outil | Rôle |
| --- | --- |
| `get_stock(ingredient)` | Chercher un ingrédient nommé et signaler une absence ou une ambiguïté. |
| `get_all_stocks()` | Retourner toutes les fiches d'ingrédients, sans filtre, tri ou limite. |
| `get_product(product)` | Consulter une fiche du catalogue, dont les prix et la marge enregistrée. |
| `get_all_products()` | Retourner toutes les fiches du catalogue, y compris les produits indisponibles, sans filtre, tri ou limite. |

Les tables fournies contiennent environ 14 ingrédients et 12 produits.
À cette échelle, transmettre la liste complète permet au modèle de répondre aux
demandes transversales : inventaire, ingrédients d'un fournisseur, stocks sous
leur seuil, produits d'une catégorie ou comparaison des marges. La lecture est
paginée, afin de récupérer toutes les lignes même si Notion répartit les
résultats sur plusieurs réponses. La liste du catalogue conserve les produits
indisponibles : leur disponibilité est une propriété explicite de chaque fiche.

Ce choix réduit le schéma des outils et le code métier à maintenir. La recherche
d'une fiche reste ciblée ; les questions globales utilisent une seule fonction
sans langage de filtres générique.

Les requêtes et la conversion des données sont réalisées par Python. La
sélection des fiches dans la liste et les comparaisons demandées sont réalisées
par le LLM : elles ne constituent pas un moteur de calcul déterministe et
peuvent comporter des erreurs. Le prompt demande de conserver les unités, de
signaler les valeurs inconnues et de ne pas comparer directement des prix par
kg avec des prix par litre, par gramme ou par unité.

La liste complète augmente les tokens transmis et l'historique conversationnel.
Cette approche est adaptée au petit jeu de données de démonstration ; une base
plus volumineuse ou des calculs critiques justifieraient des requêtes ciblées et
des agrégations validées dans le code. Les outils relisent Notion à chaque appel,
sans cache applicatif. Le modèle peut réutiliser les résultats précédents si
ceux-ci suffisent à répondre à une relance ; il doit relire les données pour une
actualisation demandée ou après une modification signalée.

## Périmètre du prototype

Les stocks et le catalogue sont connectés à Notion. La lecture des ventes,
le parcours de commande fournisseur avec SMTP et enregistrement Notion, et
l'interface Chainlit restent à développer. Le nombre d'outils ne valide pas à
lui seul tous les parcours métier du sujet.
