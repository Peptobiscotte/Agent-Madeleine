# Benchmark de Madeleine

[Accéder à la série avancée (Q6 à Q8)](#série-avancée)

## Questions à poser au modèle (Q1 à Q5)

1. Combien il me reste de beurre ?
2. Quels sont les trois produits disponibles qui ont la meilleure marge en pourcentage ?
3. Quel produit s’est le mieux vendu le 12 février et combien d’unités en ai-je vendues ?
4. Si j’augmente le prix du croissant de 10 centimes, qu’est-ce que ça change sur 100 croissants vendus ?
5. Et pour 200 ?

## Comparatif des modèles (Q1 à Q5)

### Qualité des réponses

| Modèle | Tâches réussies | Choix de l’outil | Arguments corrects | Réussite au premier essai |
|:-------|----------------:|-----------------:|-------------------:|--------------------------:|
| [Mistral Large 4](#mistral-large-4) | 100 % (5/5) | 100 % (5/5) | 100 % (5/5) | 100 % (5/5) |
| [Mistral Small Latest](#mistral-small-latest) | 100 % (5/5) | 100 % (5/5) | 100 % (5/5) | 100 % (5/5) |
| [Mistral 5 Flash](#mistral-5-flash) | 100 % (5/5) | 100 % (5/5) | 100 % (5/5) | 100 % (5/5) |
| [GPT-6 Luna](#gpt-6-luna) | 100 % (5/5) | 100 % (5/5) | 100 % (5/5) | 100 % (5/5) |

### Consommation et coût estimé

Les tokens et les appels sont des **moyennes par question**, tous appels du tour inclus. Les coûts sont en USD.

| Modèle | Tokens d’entrée | Tokens de sortie | Appels LLM | Appels outils | Coût moyen | Coût pour 1 000 questions |
|:-------|----------------:|-----------------:|-----------:|--------------:|-----------:|--------------------------:|
| [Mistral Large 4](#mistral-large-4) | 16 190,8 | 483,8 | 2 | 1 | 0,003705 | 3,7049 |
| [Mistral Small Latest](#mistral-small-latest) | 15 762,0 | 147,6 | 2 | 1 | 0,000395 | 0,3946 |
| [Mistral 5 Flash](#mistral-5-flash) | 15 873,2 | 453,4 | 2 | 1 | 0,000840 | 0,8396 |
| [GPT-6 Luna](#gpt-6-luna) | 14 140,2 | 199,8 | 2 | 1 | 0,000391 | 0,3909 |

La projection pour 1 000 questions utilise le coût moyen avant arrondi et suppose la même répartition de questions et le même usage du cache.

Les quatre modèles réussissent les cinq questions avec le même nombre d’appels. Une seule série par modèle ne permet pas de départager leur fiabilité.

- **Luna et Small sont presque à égalité sur le coût estimé.** La projection du CLI donne 0,3909 USD pour Luna contre 0,3946 USD pour Small, soit seulement 0,0037 USD d’écart pour 1 000 questions. Le classement dépend de l’usage du cache et du [tarif retenu pour Small](#mistral-small-latest).
- **Luna coûte 53,4 % de moins que Flash** sur cette série. Il génère 55,9 % de tokens de sortie en moins et précise lui aussi les limites des deux simulations de prix.
- **Flash coûte 77,3 % de moins que Large** sur cette série. Les tarifs et la part des tokens d’entrée en cache diffèrent entre Flash (94,2 %), Small (87,1 %) et Large (84,7 %).
- **Small génère 69,5 % de tokens de sortie en moins que Large.** Le CLI estime son coût inférieur de 89,3 % à celui de Large. Son classement face à Flash dépend du [tarif appliqué au cache de Small](#mistral-small-latest).

### Règles de notation

Les quatre scores sont évalués manuellement à partir des réponses et des traces du CLI. Chaque question a le même poids.

| Critère | Condition de réussite |
|:--------|:----------------------|
| Tâche réussie | La réponse satisfait la demande et concorde avec les données de l’outil. Pour Q2, citer tous les ex æquo à la limite du classement est accepté. |
| Choix de l’outil | Le modèle utilise l’outil adapté à la demande, sans appel superflu. |
| Arguments corrects | Les paramètres correspondent à la demande et au contexte. Pour un outil sans paramètre, `{}` est correct. |
| Réussite au premier essai | La tâche est réussie sans correction, nouvelle tentative ni relance de l’utilisateur. Q5 est une nouvelle demande. |

## Détail par modèle (Q1 à Q5)

### Mistral Large 4

`mistralai` · `mistral-large-4-0` · 1 conversation · 5 questions

Les cinq réponses satisfont les quatre critères. **Q2** est le seul cas d’égalité. Le modèle a cité six produits pour inclure les cinq ex æquo à 73 %, sans départager arbitrairement les deuxième et troisième places.

| Question | Outil | Résultat vérifié |
|:---------|:------|:-----------------|
| Q1 · Stock | `get_stock` | 6 kg de beurre AOP, sous le seuil de 10 kg. |
| Q2 · Marges | `get_all_products` | Flan pâtissier à 75 %, suivi de cinq produits disponibles à 73 %. |
| Q3 · Ventes | `get_sales` | Baguette tradition en tête le 12 février 2026 avec 80 unités vendues. |
| Q4 · Simulation | `simulate_profitability` | Pour 100 croissants, l’écart entre prix TTC et coût passe de 98 € à 108 € (+10 €). |
| Q5 · Contexte | `simulate_profitability` | La hausse de 0,10 € est conservée. Pour 200 croissants, l’écart passe de 196 € à 216 € (+20 €). |

| Question | Tokens d’entrée | Dont en cache | Tokens de sortie | Appels LLM | Appels outils | Coût estimé (USD) |
|:---------|----------------:|--------------:|-----------------:|-----------:|--------------:|------------------:|
| Q1       |          12 635 |         6 144 |              205 |          2 |             1 |        0,00540428 |
| Q2       |          14 051 |        12 288 |              948 |          2 |             1 |        0,00408506 |
| Q3       |          17 044 |        15 360 |              310 |          2 |             1 |        0,00290500 |
| Q4       |          17 957 |        16 896 |              547 |          2 |             1 |        0,00307412 |
| Q5       |          19 267 |        17 920 |              409 |          2 |             1 |        0,00305620 |
| **Total** | **80 954** | **68 608** | **2 419** | **10** | **5** | **0,01852466** |

### Mistral Small Latest

`mistralai` · `mistral-small-latest` · 1 conversation · 5 questions

Les cinq réponses satisfont les quatre critères. Pour **Q2**, Small donne exactement trois noms puis signale les trois autres ex æquo. Pour **Q4 et Q5**, les calculs sont justes. La formulation « gain supplémentaire » est moins précise que celle de Large, qui rappelle que l’écart entre prix TTC et coût enregistré ne mesure pas le bénéfice net.

| Question | Outil | Résultat vérifié |
|:---------|:------|:-----------------|
| Q1 · Stock | `get_stock` | 6 kg de beurre AOP, sous le seuil de 10 kg. Réapprovisionnement conseillé. |
| Q2 · Marges | `get_all_products` | Flan pâtissier à 75 %, baguette tradition et pain de campagne à 73 %. Les trois autres produits à 73 % sont mentionnés. |
| Q3 · Ventes | `get_sales` | Baguette tradition en tête le 12 février 2026 avec 80 unités vendues. |
| Q4 · Simulation | `simulate_profitability` | L’écart unitaire passe de 0,98 € à 1,08 €, soit +10 € pour 100 croissants. |
| Q5 · Contexte | `simulate_profitability` | Small conserve le produit et la hausse de 0,10 €. Pour 200 croissants, l’écart passe de 196 € à 216 € (+20 €). |

| Question | Tokens d’entrée | Dont en cache | Tokens de sortie | Appels LLM | Appels outils | Coût estimé (USD) |
|:---------|----------------:|--------------:|-----------------:|-----------:|--------------:|------------------:|
| Q1       |          13 213 |         6 400 |              104 |          2 |             1 |        0,00108435 |
| Q2       |          14 594 |        13 056 |              198 |          2 |             1 |        0,00034950 |
| Q3       |          16 318 |        15 744 |               58 |          2 |             1 |        0,00012090 |
| Q4       |          16 931 |        16 256 |              194 |          2 |             1 |        0,00021765 |
| Q5       |          17 754 |        17 152 |              184 |          2 |             1 |        0,00020070 |
| **Total** | **78 810** | **68 608** | **738** | **10** | **5** | **0,00197310** |

**Hypothèse de coût.** Le CLI applique 0,15 USD par million de tokens d’entrée hors cache, 0 USD en cache et 0,60 USD en sortie. Le [comparatif de Mistral](https://docs.mistral.ai/inference/model-selection) ne précise pas de tarif de cache pour Small. La gratuité reste donc à confirmer. Si les 68 608 tokens en cache étaient facturés au tarif d’entrée standard, la projection passerait de **0,3946 à 2,4529 USD pour 1 000 questions**.

### Mistral 5 Flash

`mistralai` · `mistral-5-0-flash` · 1 conversation · 5 questions

Flash réussit les cinq tâches au premier essai. Pour **Q4 et Q5**, il transmet le nom court `croissant` à l’outil, qui identifie bien le Croissant pur beurre. Les deux réponses distinguent l’écart entre prix TTC et coût enregistré du bénéfice net. Elles précisent aussi qu’aucun prix n’a été modifié dans Notion.

| Question | Outil | Résultat vérifié |
|:---------|:------|:-----------------|
| Q1 · Stock | `get_stock` | 6 kg de beurre AOP, sous le seuil de 10 kg. Réapprovisionnement conseillé auprès de la Laiterie du Midi. |
| Q2 · Marges | `get_all_products` | Flan pâtissier à 75 %, puis les cinq produits disponibles ex æquo à 73 %. Flash explique pourquoi il cite les cinq. |
| Q3 · Ventes | `get_sales` | Baguette tradition en tête le 12 février 2026 avec 80 unités vendues. |
| Q4 · Simulation | `simulate_profitability` | Pour 100 croissants, le prix unitaire passe de 1,40 € à 1,50 € TTC et l’écart total de 98 € à 108 € (+10 €). |
| Q5 · Contexte | `simulate_profitability` | Flash conserve la hausse de 0,10 €. Pour 200 croissants, l’écart passe de 196 € à 216 € (+20 €). |

| Question | Tokens d’entrée | Dont en cache | Tokens de sortie | Appels LLM | Appels outils | Coût estimé (USD) |
|:---------|----------------:|--------------:|-----------------:|-----------:|--------------:|------------------:|
| Q1       |          12 536 |        12 288 |              272 |          2 |             1 |        0,00052248 |
| Q2       |          14 006 |        12 288 |              742 |          2 |             1 |        0,00111318 |
| Q3       |          16 566 |        15 360 |              249 |          2 |             1 |        0,00078666 |
| Q4       |          17 422 |        16 384 |              604 |          2 |             1 |        0,00098998 |
| Q5       |          18 836 |        18 432 |              400 |          2 |             1 |        0,00078564 |
| **Total** | **79 366** | **74 752** | **2 267** | **10** | **5** | **0,00419794** |

### GPT-6 Luna

`openai` · `gpt-6-luna` · 1 conversation · 5 questions

Luna réussit les cinq tâches au premier essai. Pour **Q2**, il explique pourquoi plusieurs trios sont possibles. Pour **Q5**, il reprend le nom complet du produit identifié en Q4 et conserve la hausse de 0,10 €. Dans les deux simulations, il distingue l’écart entre prix TTC et coût enregistré du bénéfice net et rappelle que l’effet sur la demande reste inconnu.

| Question | Outil | Résultat vérifié |
|:---------|:------|:-----------------|
| Q1 · Stock | `get_stock` | 6 kg de beurre AOP, sous le seuil de 10 kg. Réapprovisionnement conseillé. |
| Q2 · Marges | `get_all_products` | Flan pâtissier à 75 %, puis cinq produits disponibles ex æquo à 73 %. Luna cite les cinq. |
| Q3 · Ventes | `get_sales` | Baguette tradition en tête le 12 février 2026 avec 80 unités vendues. |
| Q4 · Simulation | `simulate_profitability` | Pour 100 croissants, le prix unitaire passe de 1,40 € à 1,50 € TTC et l’écart total de 98 € à 108 € (+10 €). |
| Q5 · Contexte | `simulate_profitability` | Pour 200 croissants, la même hausse porte l’écart total de 196 € à 216 € (+20 €). |

| Question | Tokens d’entrée | Dont en cache | Tokens de sortie | Appels LLM | Appels outils | Coût estimé (USD) |
|:---------|----------------:|--------------:|-----------------:|-----------:|--------------:|------------------:|
| Q1       |          11 544 |         5 718 |              118 |          2 |             1 |        0,00069878 |
| Q2       |          12 857 |        11 760 |              295 |          2 |             1 |        0,00037480 |
| Q3       |          14 652 |        14 131 |              112 |          2 |             1 |        0,00024941 |
| Q4       |          15 339 |        14 977 |              261 |          2 |             1 |        0,00031647 |
| Q5       |          16 309 |        15 804 |              213 |          2 |             1 |        0,00031504 |
| **Total** | **70 701** | **62 390** | **999** | **10** | **5** | **0,00195450** |

Le cache couvre **88,2 % des tokens d’entrée** sur la conversation. Le calcul du CLI utilise les tarifs de 0,10 USD par million de tokens d’entrée hors cache, 0,01 USD en cache et 0,50 USD en sortie.


## Série avancée

### Questions à poser

**Q6.** Quel est mon chiffre d’affaires total du mois de février 2026 ? Donne-moi également les trois produits qui ont généré le plus de chiffre d’affaires et leur contribution respective en pourcentage du total.

**Q7.** Parmi les trois produits les plus vendus en quantité durant le mois de février 2026, lequel possède la meilleure marge en pourcentage ? Donne-moi pour chacun sa quantité vendue, son chiffre d’affaires et sa marge.

**Q8.** Si je reproduis exactement les ventes de croissants du mois de février 2026, est-il plus intéressant d’augmenter leur prix de 10 centimes ou de proposer une remise de 5 % en supposant que cela augmente les quantités vendues de 20 % ? Compare les deux scénarios avec la situation actuelle et chiffre les différences. Arrondis les quantités à l’entier le plus proche.

### Comparatif avancé

| Modèle | Tâches réussies | Choix de l’outil | Arguments corrects | Réussite au premier essai |
|:-------|----------------:|-----------------:|-------------------:|--------------------------:|
| [GPT-6 Luna](#gpt-6-luna-série-avancée) | 33,3 % (1/3) | 33,3 % (1/3) | 66,7 % (2/3) | 0 % (0/3) |
| [Mistral 5 Flash](#mistral-5-flash-série-avancée) | 100 % (3/3) | 100 % (3/3) | 100 % (3/3) | 100 % (3/3) |
| [Mistral Small Latest](#mistral-small-latest-série-avancée) | 0 % (0/3) | 66,7 % (2/3) | 66,7 % (2/3) | 0 % (0/3) |
| [Mistral Large 4](#mistral-large-4-série-avancée) | 100 % (3/3) | 66,7 % (2/3) | 100 % (3/3) | 100 % (3/3) |

Les moyennes par question incluent tous les appels, y compris les corrections. Les coûts sont en USD.

| Modèle | Tokens d’entrée | Tokens de sortie | Appels LLM | Appels outils | Coût moyen | Coût pour 1 000 questions |
|:-------|----------------:|-----------------:|-----------:|--------------:|-----------:|--------------------------:|
| [GPT-6 Luna](#gpt-6-luna-série-avancée) | 22 760,7 | 1 440,3 | 2,33 | 3,33 | 0,001175 | 1,1754 |
| [Mistral 5 Flash](#mistral-5-flash-série-avancée) | 22 701,7 | 3 083,3 | 2 | 1,67 | 0,002639 | 2,6391 |
| [Mistral Small Latest](#mistral-small-latest-série-avancée) | 18 967,0 | 551,7 | 2 | 2,33 | 0,000437 | 0,4369 |
| [Mistral Large 4](#mistral-large-4-série-avancée) | 22 046,0 | 2 421,0 | 2 | 2 | 0,009764 | 9,7643 |

**Large et Flash réussissent les trois tâches au premier essai.** Sur cette série, le coût estimé de Large atteint **3,70 fois celui de Flash**, malgré une sortie plus courte (7 263 tokens contre 9 250). Les tarifs diffèrent et le cache couvre 77,4 % des tokens d’entrée de Large contre 94,7 % pour Flash.

Sur ces trois questions, Flash réussit **3 tâches sur 3** contre **1 sur 3** pour Luna. Il effectue deux fois moins d’appels d’outils (5 contre 10), mais génère 9 250 tokens de sortie contre 4 321. Son coût estimé atteint **2,25 fois celui de Luna**.

Small génère le moins de tokens de sortie (1 655), mais **aucune des trois réponses ne passe la vérification numérique**. Son estimation de coût dépend fortement du [tarif du cache](#mistral-small-latest-série-avancée), qui concerne 96,3 % de ses tokens d’entrée.

**Conditions de comparaison.** Le plafond de sortie par appel est passé de 2 500 tokens pour Luna à 8 000 pour la série complète de Flash. Les scores et les coûts de Flash portent uniquement sur cette série. Le premier essai isolé de Q6, tronqué avec le plafond de 2 500 tokens, est exclu. Une comparaison à plafond identique reste à faire.

Les [règles de notation](#règles-de-notation) s’appliquent par question. Pour réussir la tâche, tous les chiffres demandés doivent être corrects à la précision affichée. Les arguments sont évalués sur l’ensemble des appels du tour. Une correction peut valider la réponse finale, mais elle ne rétablit pas la réussite au premier essai.

### Références de calcul

Les 53 lignes de ventes couvrent le **2 au 15 février 2026**. Leur chiffre d’affaires cumulé atteint **3 809,70 €**. Le reste du mois est inconnu. Les trois premiers produits sont les mêmes en quantité et en chiffre d’affaires sur cet échantillon.

| Produit | Unités vendues | CA enregistré | Part du CA | Marge du catalogue |
|:--------|---------------:|--------------:|-----------:|-------------------:|
| Baguette tradition | 1 343 | 1 745,90 € | 45,83 % | 73 % |
| Croissant pur beurre | 622 | 870,80 € | 22,86 % | 70 % |
| Pain au chocolat | 412 | 618,00 € | 16,22 % | 68 % |

Pour Q8, une hausse de volume de 20 % porte les ventes de 622 à 746,4 croissants, arrondis à **746**. Le coût unitaire reste à 0,42 €.

| Scénario | Quantité | Prix TTC | CA | Écart total entre prix TTC et coût | Variation de l’écart |
|:---------|---------:|---------:|---:|----------------------------------:|---------------------:|
| Actuel | 622 | 1,40 € | 870,80 € | 609,56 € | — |
| Hausse de 0,10 € | 622 | 1,50 € | 933,00 € | 671,76 € | +62,20 € |
| Remise de 5 % et volume en hausse de 20 % | 746 | 1,33 € | 992,18 € | 678,86 € | +69,30 € |

Si les ventes augmentent comme prévu, la remise donne un écart supérieur de **7,10 €** à celui de la hausse de prix. Cet écart ne mesure pas le bénéfice net.

### GPT-6 Luna série avancée

`openai` · `gpt-6-luna` · 1 conversation · 3 questions

| Question | Tâche réussie | Choix de l’outil | Arguments corrects | Réussite au premier essai |
|:---------|:-------------:|:----------------:|:------------------:|:-------------------------:|
| Q6 · Chiffre d’affaires | Non | Oui | Oui | Non |
| Q7 · Quantités et marges | Non | Non | Oui | Non |
| Q8 · Simulations | Oui | Non | Non | Non |

- **Q6.** Luna appelle `get_all_sales` une fois. Le total, la période, le classement et les montants sont justes. Une erreur de 0,02 point suffit à faire échouer la tâche selon la grille stricte. Luna indique 16,20 % pour le pain au chocolat, alors que 618 ÷ 3 809,70 × 100 donne **16,22 %** après arrondi.
- **Q7.** Luna identifie la baguette comme le produit à la meilleure marge et donne les bons chiffres d’affaires et les bonnes marges. Il annonce **624 croissants au lieu de 622**. Les trois noms transmis à `get_product` sont corrects. Le choix de l’outil échoue car le prompt prévoit une lecture avec `get_all_products` pour comparer plusieurs produits.
- **Q8.** Luna lance trois simulations avec 624 et 749 unités, puis les relance spontanément avec **622 et 746**. La réponse finale concorde avec les trois scénarios de référence. Les trois appels superflus et les quantités initiales erronées expliquent les échecs sur les outils, les arguments et le premier essai.

| Question | Tokens d’entrée | Dont en cache | Tokens de sortie | Appels LLM | Appels outils | Coût estimé (USD) |
|:---------|----------------:|--------------:|-----------------:|-----------:|--------------:|------------------:|
| Q6       |          13 816 |        11 458 |            1 127 |          2 |             1 |        0,00091388 |
| Q7       |          19 242 |        17 281 |              906 |          2 |             3 |        0,00082191 |
| Q8       |          35 224 |        31 954 |            2 288 |          3 |             6 |        0,00179054 |
| **Total** | **68 282** | **60 693** | **4 321** | **7** | **10** | **0,00352633** |

### Mistral 5 Flash série avancée

`mistralai` · `mistral-5-flash` · 1 conversation · 3 questions

| Question | Tâche réussie | Choix de l’outil | Arguments corrects | Réussite au premier essai |
|:---------|:-------------:|:----------------:|:------------------:|:-------------------------:|
| Q6 · Chiffre d’affaires | Oui | Oui | Oui | Oui |
| Q7 · Quantités et marges | Oui | Oui | Oui | Oui |
| Q8 · Simulations | Oui | Oui | Oui | Oui |

- **Q6.** Après un appel à `get_all_sales`, Flash retrouve les 3 809,70 € enregistrés du 2 au 15 février et les trois parts exactes après arrondi. Les trois produits représentent ensemble 3 234,70 €, soit 84,91 % du total.
- **Q7.** Flash réutilise les ventes et appelle `get_all_products` une seule fois. Les quantités, chiffres d’affaires et marges concordent avec les références. La baguette tradition arrive en tête avec 73 % de marge.
- **Q8.** Les trois appels à `simulate_profitability` utilisent les bonnes quantités dès le départ (622, 622 et 746). Flash chiffre l’avantage de la remise à **7,10 €** sous l’hypothèse de 20 % de ventes supplémentaires. Il montre aussi qu’à volume fixe de 746 unités, la remise seule réduirait l’écart de 52,22 €.

| Question | Tokens d’entrée | Dont en cache | Tokens de sortie | Appels LLM | Appels outils | Coût estimé (USD) |
|:---------|----------------:|--------------:|-----------------:|-----------:|--------------:|------------------:|
| Q6       |          14 819 |        14 336 |            3 498 |          2 |             1 |        0,00255863 |
| Q7       |          25 058 |        23 552 |            1 011 |          2 |             1 |        0,00151166 |
| Q8       |          28 228 |        26 624 |            4 741 |          2 |             3 |        0,00384704 |
| **Total** | **68 105** | **64 512** | **9 250** | **6** | **5** | **0,00791733** |

### Mistral Small Latest série avancée

`mistralai` · `mistral-small-latest` · 1 conversation · 3 questions

| Question | Tâche réussie | Choix de l’outil | Arguments corrects | Réussite au premier essai |
|:---------|:-------------:|:----------------:|:------------------:|:-------------------------:|
| Q6 · Chiffre d’affaires | Non | Oui | Oui | Non |
| Q7 · Quantités et marges | Non | Non | Oui | Non |
| Q8 · Simulations | Non | Oui | Non | Non |

- **Q6.** Small appelle correctement `get_all_sales`, puis annonce 1 978,40 € pour le mois entier. Les 53 lignes totalisent **3 809,70 € du 2 au 15 février**. Les trois contributions annoncées atteignent 125,41 % du total. L’arrondi ne peut pas expliquer cet écart.
- **Q7.** Small retrouve les trois bons produits et leurs marges, dont la meilleure pour la baguette tradition (73 %). Les trois quantités et les trois chiffres d’affaires sont faux. Comme pour Luna, les noms fournis à `get_product` sont corrects, mais les trois appels remplacent la lecture unique de `get_all_products` prévue pour cette comparaison.
- **Q8.** Small choisit bien `simulate_profitability` pour les trois scénarios. Il omet la quantité pour le prix actuel et la hausse, puis transmet 830 unités pour la remise. Il reprend les **692 croissants de Q7 au lieu des 622 enregistrés**, ce qui fausse les trois totaux. Il recommande bien la remise sous l’hypothèse de hausse des ventes, mais chiffre son avantage à **7,94 € au lieu de 7,10 €**.

| Question | Tokens d’entrée | Dont en cache | Tokens de sortie | Appels LLM | Appels outils | Coût estimé (USD) |
|:---------|----------------:|--------------:|-----------------:|-----------:|--------------:|------------------:|
| Q6       |          15 897 |        15 488 |              312 |          2 |             1 |        0,00024855 |
| Q7       |          19 634 |        18 944 |              318 |          2 |             3 |        0,00029430 |
| Q8       |          21 370 |        20 352 |            1 025 |          2 |             3 |        0,00076770 |
| **Total** | **56 901** | **54 784** | **1 655** | **6** | **7** | **0,00131055** |

Le calcul reprend [l’hypothèse du CLI pour Small](#mistral-small-latest) qui compte les tokens en cache à 0 USD. Si ces tokens étaient facturés au tarif d’entrée standard, la projection passerait de **0,4369 à 3,1761 USD pour 1 000 questions**.

### Mistral Large 4 série avancée

`mistralai` · `mistral-large-4-0` · 1 conversation · 3 questions

| Question | Tâche réussie | Choix de l’outil | Arguments corrects | Réussite au premier essai |
|:---------|:-------------:|:----------------:|:------------------:|:-------------------------:|
| Q6 · Chiffre d’affaires | Oui | Oui | Oui | Oui |
| Q7 · Quantités et marges | Oui | Non | Oui | Oui |
| Q8 · Simulations | Oui | Oui | Oui | Oui |

- **Q6.** Après un appel à `get_all_sales`, Large retrouve les 3 809,70 € enregistrés du 2 au 15 février. Les trois premiers produits représentent 3 234,70 €, soit 84,91 % du total. Les montants des huit autres produits sont également exacts.
- **Q7.** Les quantités, chiffres d’affaires et marges sont exacts dès la première réponse. Large identifie la baguette tradition en tête à 73 %. Comme pour Luna et Small, le choix de l’outil est pénalisé pour trois appels à `get_product` au lieu d’un seul à `get_all_products`. Les trois noms transmis sont corrects.
- **Q8.** Deux appels à `simulate_profitability` suffisent. Le premier fournit déjà l’écart actuel (609,56 €) et celui après la hausse (671,76 €) pour 622 unités. Le second donne 678,86 € avec la remise pour 746 unités. Large chiffre correctement l’avantage de la remise à **7,10 €** et précise qu’il dépend de la hausse des ventes.

| Question | Tokens d’entrée | Dont en cache | Tokens de sortie | Appels LLM | Appels outils | Coût estimé (USD) |
|:---------|----------------:|--------------:|-----------------:|-----------:|--------------:|------------------:|
| Q6       |          14 972 |         6 144 |            3 163 |          2 |             1 |        0,01325198 |
| Q7       |          23 907 |        19 968 |            1 817 |          2 |             3 |        0,00797076 |
| Q8       |          27 259 |        25 088 |            2 283 |          2 |             2 |        0,00807016 |
| **Total** | **66 138** | **51 200** | **7 263** | **6** | **6** | **0,02929290** |

## Conclusion

**Je retiens Mistral 5 Flash comme modèle par défaut pour Madeleine.** Les quatre modèles ont réussi les cinq premières questions. La différence s’est faite sur l’analyse des ventes et les simulations de prix. Sur la série avancée complète, Flash est le seul à avoir obtenu 3/3 sur les quatre critères. Pour comparer les marges en Q7, il a notamment réutilisé les ventes déjà consultées et récupéré le catalogue en un seul appel.

**Mistral Large 4** a lui aussi donné les trois bonnes réponses dès le premier essai. Son coût estimé sur la série avancée atteint toutefois 9,76 USD pour 1 000 questions, contre 2,64 USD pour Flash. Sur les tâches testées, je n’ai pas constaté de gain de précision qui justifie ce surcoût.

**GPT-6 Luna** reste une option économique pour les consultations simples. Sur la première série, son coût estimé est de 0,39 USD pour 1 000 questions, contre 0,84 USD pour Flash. Je privilégie néanmoins un seul modèle pour l’instant, car une simple consultation peut déboucher sur une demande de calcul dans la même conversation. Luna a réussi une seule des trois tâches avancées et **Mistral Small Latest** a commis des erreurs numériques sur les trois.

Ce choix reste provisoire. Le comparatif repose sur une seule série complète par modèle et par niveau de difficulté.
