# Agent Madeleine

Prototype local d'assistant pour Madeleine Croûton, boulangère-pâtissière.
Il consulte dans Notion des données fictives de stocks, de catalogue et de
ventes. Il peut consulter l'historique des commandes fournisseurs, envoyer une
nouvelle commande par SMTP et l'enregistrer dans Notion.

## Installation et lancement

Prérequis : Python 3.14 ou supérieur et uv.

```bash
make install
```

Créer un fichier `.env` à partir de `.env.example`, puis renseigner la clé
Mistral, le fournisseur, le modèle, le jeton Notion et les identifiants des
sources de stock, de catalogue, de ventes et de commandes. Les champs
`DATABASE_ID` identifient les bases ; les champs `DATA_SOURCE_ID` identifient
les sources à interroger.
Les bases doivent être accessibles à l'intégration Notion.

Renseigner aussi `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`
et `SMTP_FROM`. L'envoi utilise STARTTLS avec vérification du certificat,
généralement sur le port 587 ou le port STARTTLS indiqué par le service.
Pour la démonstration, utiliser les paramètres de la sandbox Mailtrap :
les messages seront consultables dans cette sandbox.

```bash
make run_cli
```

Saisir `/quit` pour terminer. Le CLI affiche les appels d'outils, leurs résultats
et les tokens de l'échange lorsque le fournisseur les renseigne. Cette commande
effectue de vrais appels au LLM et à Notion. Une demande explicite de commande
déclenche également un véritable envoi SMTP et une écriture dans Notion.

Exemples : « Prépare le mail pour commander 50 kg de farine T65 » produit un
brouillon dans la conversation ; « Envoie-le » appelle l'outil de commande.
Une quantité ou une unité manquante doit être précisée avant l'envoi.

```bash
make run_notion_check
```

Le diagnostic Notion permet d'inspecter les bases et leurs propriétés ; son
contenu évolue selon les vérifications en cours et n'appelle pas le LLM.

```bash
uv run python -m src.interfaces.check_smtp
```

Ce diagnostic envoie un mail de test à `SMTP_TEST_RECIPIENT`, sans utiliser
les coordonnées d'un fournisseur ni écrire dans Notion.

Le jeton et les autres secrets restent dans `.env`, ignoré
par Git ; `.env.example` contient uniquement des variables vides et des valeurs
de configuration non sensibles.

## Architecture actuelle

- `src/integrations/` : client Notion, requêtes paginées et conversion des fiches.
- `src/tools/` : fonctions métier exposées au modèle avec LangChain.
- `src/services/` : validation, composition du mail, envoi et reprise des commandes.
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
| `get_sales(date)` | Consulter les ventes d'une date au format `YYYY-MM-DD`. |
| `get_all_sales()` | Récupérer l'historique complet pour analyser plusieurs dates. |
| `get_orders(date)` | Consulter les commandes enregistrées à une date au format `YYYY-MM-DD`. |
| `get_all_orders()` | Lire toutes les commandes, y compris les brouillons, pour consulter l'historique ou plusieurs dates. |
| `place_supplier_order(ingredient, quantity, unit)` | Résoudre le fournisseur, envoyer le mail et enregistrer la commande. |
| `resume_supplier_order(reference)` | Reprendre uniquement l'enregistrement Notion d'une commande partielle. |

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
des agrégations validées dans le code. Les outils de lecture relisent Notion
à chaque appel, sans cache applicatif. Le modèle peut réutiliser les résultats si
ceux-ci suffisent à répondre à une relance ; il doit relire les données pour une
actualisation demandée ou après une modification signalée.

## Commandes et reprise

La lecture des commandes fournit la référence, le fournisseur, l'email, la
date, les produits commandés, le montant estimé, le statut, les notes et le
lien Notion. Les résultats sont paginés et tous les statuts sont inclus.
Les champs facultatifs inconnus restent à `None`, et les produits commandés
restent du texte. Le montant estimé ne constitue pas un montant facturé.

Exemples de consultation : « Qu'ai-je commandé le 23 décembre 2026 ? » utilise
la recherche par date ; « Liste toutes mes commandes » ou « Quelles commandes
sont marquées comme livrées ? » utilise la liste complète. Le modèle sélectionne
les fiches utiles sans envoyer de mail ni créer de ligne. Une liste vide ne
prouve pas l'absence d'envoi SMTP.

Une commande relit sa fiche de stock pour obtenir le fournisseur, son email,
l'unité et le prix. Python valide la quantité et l'unité, puis génère une
référence unique et la date réelle à Paris. Le modèle ne reçoit pas les
identifiants SMTP et ne fournit pas l'adresse destinataire à l'outil.

Si SMTP réussit mais que l'écriture Notion n'est pas confirmée, les données
de reprise sont conservées dans un dictionnaire de session partagé entre les
deux outils. La reprise recherche la référence avant de créer une ligne ;
elle n'envoie aucun mail. Les reprises sont sérialisées dans cette instance.
Les données de reprise sont perdues au redémarrage. Cette protection ne fournit
pas une contrainte d'unicité entre plusieurs processus.

Si l'envoi SMTP lui-même est incertain, l'agent le signale et ne renvoie pas
automatiquement la commande. Un succès SMTP n'atteste pas de la livraison,
de la lecture du mail ou de la confirmation du fournisseur. Les stocks ne sont
pas modifiés par une commande.

## Vérifications et périmètre

Le parcours complet de commande a été confirmé manuellement par le développeur :
le LLM sélectionne l'outil, le mail est reçu dans la sandbox Mailtrap et une
ligne contenant les données attendues est créée dans Notion.

Des vérifications avec services simulés ont également été effectuées pendant
le développement, notamment pour l'échec d'écriture après un envoi SMTP réussi
et la reprise sans deuxième email. Elles ne constituent pas une validation
réelle de ces scénarios d'échec auprès des services externes.

La consultation des commandes par date et de l'historique complet est vérifiée
localement avec un modèle et des réponses Notion simulés, sans appel externe.

Les stocks, le catalogue, les ventes et les commandes sont branchés au CLI.
La fonction métier supplémentaire du troisième outil reste à développer.
Le nombre d'outils ne valide pas à lui seul tous les parcours métier du sujet.
