# Agent Madeleine

Prototype local d'assistant pour Madeleine Croûton, boulangère-pâtissière.
Il consulte dans Notion des données fictives de stocks, de catalogue et de
ventes. Il peut consulter l'historique des commandes fournisseurs, envoyer une
nouvelle commande par SMTP et l'enregistrer dans Notion, ainsi que simuler
l'effet d'un changement de prix sur un produit.

## Installation et lancement

Prérequis : uv et make. La commande d'installation installe Python 3.13 si
nécessaire, puis synchronise les dépendances depuis `uv.lock` sans le modifier.
Le fichier `.python-version` sélectionne Python 3.13 : Chainlit 2.12 ne prend
pas en charge Python 3.14.

```bash
make install
```

Pour vérifier le projet hors ligne, lancer `make test` après l'installation.
Aucun fichier `.env` ni accès aux services externes n'est nécessaire pour les tests.

Pour utiliser l'agent, créer un fichier `.env` à partir de `.env.example`, puis renseigner la clé
Mistral, le fournisseur, le modèle, le jeton Notion et les identifiants des
sources de stock, de catalogue, de ventes et de commandes. Les champs
`DATABASE_ID` identifient les bases ; les champs `DATA_SOURCE_ID` identifient
les sources à interroger.
Les bases doivent être accessibles à l'intégration Notion.
L'exemple utilise Mistral 5 Flash (`mistralai`, `mistral-5-flash`), le modèle
retenu lors de la [série avancée](BENCHMARK.md#série-avancée).
Un fichier `.env` existant conserve ses propres réglages.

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

## Interface Chainlit

```bash
make run_ui
```

Ouvrir <http://127.0.0.1:8000>. Une nouvelle conversation propose quatre
suggestions : vérifier les stocks, consulter les ventes, simuler un nouveau
prix et préparer une commande. Cliquer sur une suggestion envoie la question
correspondante à l'agent ; il reste possible d'écrire librement.

L'interface initialise un agent par session avec la configuration du `.env`.
L'affichage des suggestions ne consomme aucun token ; envoyer un message
effectue de vrais appels au LLM et peut déclencher les outils Notion ou SMTP
selon la demande. La suggestion de commande demande uniquement une préparation,
sans envoi de mail. Les appels d'outils et leurs résultats sont repliables ;
les métriques de tokens restent affichées dans le CLI.

Les suggestions restent visibles jusqu'au premier message. Le fichier
`.chainlit/config.toml` et les ressources de `public/` partagent les réglages
et l'apparence de l'interface ; les traductions générées restent ignorées.

La commande utilise `uv run python -m chainlit` depuis la racine du projet,
afin de rendre les imports `from src...` accessibles. Elle recharge
l'application après une modification du code.
Arrêter le serveur avec `Ctrl+C`.

La reprise automatique après une déconnexion n'est pas encore prise en charge :
le client Notion est fermé à la déconnexion. Démarrer une nouvelle conversation
pour retrouver un agent utilisable ; l'historique et les commandes en attente
de la session précédente ne sont pas repris.

Chainlit est utilisé pour ce prototype ; sa documentation le signale comme
[archivé et non maintenu](https://docs.chainlit.io/get-started/installation).

## Architecture actuelle

- `src/integrations/` : client Notion, requêtes paginées et conversion des fiches.
- `src/tools/` : fonctions métier exposées au modèle avec LangChain.
- `src/services/` : synthèse des ventes, simulation de prix et gestion des commandes.
- `src/agent/` : modèle, prompt système, état et graphe LangGraph.
- `src/interfaces/` : conversations CLI et Chainlit, et diagnostic Notion.

Le graphe alterne entre le modèle et `ToolNode` tant que le modèle demande des
outils. `InMemorySaver` conserve les messages pendant la session ; ils sont
perdus à l'arrêt du processus. Le client Notion est partagé par les outils et
fermé à la sortie du CLI, y compris en cas d'erreur.

`src/agent/factory.py` centralise la construction du modèle, des douze outils
et du graphe dans `build_agent(client)`. Chaque appel crée sa propre mémoire
et ses commandes en attente. L'interface charge les variables d'environnement,
crée le client Notion et assure sa fermeture. Le CLI et Chainlit utilisent
cette même fonction.

## Pourquoi des outils ciblés et des listes complètes ?

| Outil | Rôle |
| --- | --- |
| `get_stock(ingredient)` | Chercher un ingrédient nommé et signaler une absence ou une ambiguïté. |
| `get_all_stocks()` | Retourner toutes les fiches d'ingrédients, sans filtre, tri ou limite. |
| `get_product(product)` | Consulter une fiche du catalogue, dont les prix et la marge enregistrée. |
| `get_all_products()` | Retourner toutes les fiches du catalogue, y compris les produits indisponibles, sans filtre, tri ou limite. |
| `simulate_profitability(product, new_price=None, price_delta=None, discount_percent=None, quantity=None)` | Comparer un scénario de prix au prix actuel avec des calculs Python, sans modifier Notion. |
| `get_sales_summary(start_date=None, end_date=None, sort_by="revenue", limit=None)` | Calculer les totaux, les parts du CA et le classement par produit. |
| `get_sales(date)` | Afficher les lignes individuelles d'une date au format `YYYY-MM-DD`. |
| `get_all_sales()` | Afficher les lignes individuelles de tout l'historique. |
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

Pour les lectures et simulations, parmi les résultats de la recherche Notion,
un nom exact unique est prioritaire après suppression des espaces aux extrémités
et comparaison sans distinction de casse. En l'absence de correspondance exacte,
une seule fiche partielle suffit. Plusieurs noms exacts ou plusieurs résultats
partiels exigent une précision. Pour envoyer une commande, la recherche Notion
doit toujours renvoyer une seule fiche.

Le modèle sélectionne encore les fiches et compare les données pour les stocks,
les marges du catalogue et les commandes. Ces opérations peuvent comporter des
erreurs. Le prompt demande de conserver les unités, de signaler les valeurs
inconnues et de ne pas comparer directement des prix par kg avec des prix par
litre, par gramme ou par unité.

La liste complète augmente les tokens transmis et l'historique conversationnel.
Cette approche est adaptée au petit jeu de données de démonstration ; une base
plus volumineuse ou des calculs critiques justifieraient des requêtes ciblées et
des agrégations validées dans le code. Les outils de lecture relisent Notion
à chaque appel, sans cache applicatif. Le modèle peut réutiliser les résultats si
ceux-ci suffisent à répondre à une relance ; il doit relire les données pour une
actualisation demandée ou après une modification signalée.

## Synthèse des ventes

Pour « Quels sont les trois produits qui ont généré le plus de CA en février
2026 ? », l'agent peut appeler l'outil suivant.

```python
get_sales_summary(
    start_date="2026-02-01", end_date="2026-02-28", sort_by="revenue", limit=3
)
```

Les deux bornes sont incluses. Sans bornes, le calcul porte sur tout l'historique.
Pour une journée, l'outil passe deux dates identiques et interroge Notion sur
cette date. Pour les autres périodes, Python filtre l'historique en mémoire.

Python regroupe les lignes par produit et additionne les quantités et le CA
enregistré. Le classement porte sur le CA (`revenue`) ou le volume (`quantity`).
La limite conserve les ex æquo. Chaque part du CA utilise le total de la période
avant application de la limite. Les montants et pourcentages sont arrondis à deux
décimales avec `Decimal` et `ROUND_HALF_UP`.

Le résultat indique les dates demandées, la première et la dernière date observées,
le nombre de jours renseignés et le nombre de lignes. Dans le [jeu de référence](BENCHMARK.md#références-de-calcul),
les 3 809,70 € couvrent les ventes enregistrées du 2 au 15 février. Les autres
jours restent inconnus. Sans ligne, les totaux valent `null`. Un CA enregistré
à zéro reste zéro et les parts sont alors indéfinies.

## En cas d'erreur

Les lectures signalent un échec avec un code `error`, un message en français et
un indicateur `retryable`. Une fiche de vente invalide peut bloquer la synthèse
de tout l'historique. L'outil ne fournit alors aucun total partiel. En cas
d'indisponibilité temporaire, il est possible de renouveler la consultation.

Après un échec du modèle ou d'un outil, le CLI et Chainlit permettent de poursuivre
la conversation sans rejouer le tour. En cas de doute sur une commande, vérifier
les envois SMTP et Notion avant de passer une nouvelle commande. Une interruption
pendant l'envoi peut laisser un mail sans enregistrement ni reprise disponible.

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

## Troisième outil métier : simulation de prix

Ce choix aide Madeleine à comparer un changement de prix avant de l'appliquer.
L'outil relit le catalogue pour retrouver le produit, son prix TTC et son coût
de revient, puis délègue les calculs à une fonction Python indépendante du LLM.
Il est exposé dans le CLI via `simulate_profitability` et ne modifie pas Notion.

Une seule modification est acceptée à la fois :

- `new_price` : nouveau prix TTC en euros, positif ou nul.
- `price_delta` : variation en euros, par exemple `0.10` pour dix centimes.
- `discount_percent` : remise sur le prix actuel, entre 0 et 100.

La quantité est facultative et doit être un entier positif. Sans quantité,
seuls les résultats unitaires sont fournis, et les totaux restent à `None`.
Une simulation au prix actuel peut utiliser `price_delta=0`.

Exemples : « Quel est l'impact si j'augmente la baguette de 10 centimes ? »,
« Et pour 200 baguettes ? » ou « Et avec une remise de 10 % ? ». Le modèle
retrouve les paramètres dans la conversation et appelle le calcul pour chaque
nouveau scénario. Un produit ambigu demande une précision.

Les prix, le coût et les résultats sont arrondis au centime avec `Decimal`
et `ROUND_HALF_UP`. Les écarts représentent le prix TTC moins le coût enregistré.
La base fiscale du coût étant inconnue, ils restent indicatifs et ne sont pas
des bénéfices nets. Le coût et le volume vendu sont supposés inchangés ; aucune
variation de demande n'est prédite. La marge en pourcentage du catalogue est
conservée et n'est pas recalculée par cet outil.

Le calcul du prix nécessaire pour atteindre un pourcentage de marge cible
est hors périmètre. L'agent ne doit pas déduire un prix d'une formule de marge
supposée : il peut simuler un prix ou une variation choisis par Madeleine.

## Vérifications et périmètre

```bash
make test
uv run pytest -q tests/unit
uv run pytest -q tests/integration
```

La première commande lance les deux suites. Les tests unitaires couvrent les
calculs de prix et de ventes. Les tests d'intégration utilisent les vrais outils
et le graphe avec un modèle programmé et des services simulés. Les lignes de
vente synthétiques reproduisent des totaux du benchmark. Elles ne constituent
pas un export des 53 lignes originales.

Pour contrôler le choix réel des outils et les réponses du modèle, rejouer
[Q1 à Q5 puis Q6 à Q8](BENCHMARK.md) dans deux conversations distinctes.
Pour Q3, Q6 et Q7, vérifier l'utilisation de la synthèse ou la réutilisation
d'un résumé suffisant. Les résultats historiques précèdent cet outil.

Le parcours complet de commande a été confirmé manuellement par le développeur :
le LLM sélectionne l'outil, le mail est reçu dans la sandbox Mailtrap et une
ligne contenant les données attendues est créée dans Notion.

Des vérifications avec services simulés ont également été effectuées pendant
le développement, notamment pour l'échec d'écriture après un envoi SMTP réussi
et la reprise sans deuxième email. Elles ne constituent pas une validation
réelle de ces scénarios d'échec auprès des services externes.

La consultation des commandes par date et de l'historique complet est vérifiée
localement avec un modèle et des réponses Notion simulés, sans appel externe.

Les calculs de simulation et leur branchement dans le CLI et le graphe sont
vérifiés localement avec un modèle et des réponses Notion simulés. La sélection
et l'appel de cet outil par un véritable LLM ont été observés dans un test
manuel. Cela ne valide pas les demandes de marge cible, hors périmètre du
calcul ; le prompt rappelle cette limite.

Les stocks, le catalogue, les ventes, les commandes et la simulation de prix
sont branchés au CLI. La simulation constitue le troisième parcours métier.
Le nombre d'outils ne valide pas à lui seul tous les parcours métier du sujet.
