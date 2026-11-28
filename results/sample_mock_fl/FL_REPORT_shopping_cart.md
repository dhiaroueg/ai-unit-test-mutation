# Localisation de défauts – `shopping_cart`

_Modèle : `mock:heuristic-v1` – 12 bugs injectés – ex-aequo : `average`_

> ⚠️ Moteur `mock` : la « localisation IA » n'est qu'une heuristique de base (lignes de la trace / fonction citée dans les tests). Ne pas l'interpréter comme la performance d'un LLM.

## Résultats agrégés

Top-N = % de bugs dont la ligne fautive est parmi les N premières lignes proposées (↑ mieux) ; EXAM = part moyenne des lignes exécutables à lire avant de trouver le bug (↓ mieux).

| Méthode | Top-1 | Top-3 | Top-5 | Top-10 | Rang moyen | EXAM moyen |
|---|---:|---:|---:|---:|---:|---:|
| Ochiai (SBFL) | 66.7 % | 91.7 % | 91.7 % | 91.7 % | 2.54 | 0.040 |
| Tarantula (SBFL) | 16.7 % | 75.0 % | 91.7 % | 91.7 % | 3.62 | 0.057 |
| IA + indice Ochiai (hybride) | 8.3 % | 25.0 % | 41.7 % | 41.7 % | 39.08 | 0.602 |
| IA seule (code + tests en échec) | 8.3 % | 25.0 % | 41.7 % | 41.7 % | 39.08 | 0.602 |

## Détail par bug (rang de la ligne fautive ; ↓ mieux)

| Bug | Ligne | Tests ✗/✓ | Ochiai (SBFL) | Tarantula (SBFL) | IA + indice Ochiai (hybride) | IA seule (code + tests en échec) |
|---|---:|---:|---:|---:|---:|---:|
| `shopping_cart:98:AOR:60` | 98 | 13/618 | 1.0 | 2.0 | 65.0 | 65.0 |
| `shopping_cart:39:ROR:13` | 39 | 270/361 | 1.0 | 3.5 | 65.0 | 65.0 |
| `shopping_cart:107:RVR:72` | 107 | 46/585 | 1.0 | 1.0 | 65.0 | 65.0 |
| `shopping_cart:66:SDL:33` | 66 | 20/611 | 1.0 | 1.5 | 65.0 | 65.0 |
| `shopping_cart:103:UOI:64` | 103 | 109/522 | 1.0 | 4.0 | 2.0 | 2.0 |
| `shopping_cart:99:AOR:62` | 99 | 8/623 | 15.5 | 18.5 | 65.0 | 65.0 |
| `shopping_cart:106:CRP:70` | 106 | 31/600 | 1.0 | 1.0 | 5.0 | 5.0 |
| `shopping_cart:105:ROR:68` | 105 | 66/565 | 1.0 | 3.0 | 4.0 | 4.0 |
| `shopping_cart:22:RVR:8` | 22 | 228/403 | 1.0 | 1.5 | 1.0 | 1.0 |
| `shopping_cart:62:SDL:30` | 62 | 39/592 | 2.0 | 2.5 | 65.0 | 65.0 |
| `shopping_cart:111:AOR:75` | 111 | 22/609 | 3.0 | 3.0 | 2.0 | 2.0 |
| `shopping_cart:60:CRP:28` | 60 | 6/625 | 2.0 | 2.0 | 65.0 | 65.0 |

## Lecture critique (à discuter dans le rapport)

- Les bugs injectés sont des **mutations d'une seule ligne** : plus faciles que des défauts réels (multi-lignes, omissions de code). Une validation sur BugsInPy est recommandée.
- Le SBFL dépend de la **qualité de la suite** : peu de tests passants ou une couverture uniforme donnent beaucoup d'ex-aequo (voir le choix `tie-break`).
- Une IA qui voit le code et les messages d'échec peut raisonner sur la **sémantique** (que le SBFL ignore) ; mais elle peut aussi halluciner des numéros de ligne : d'où la validation JSON et le mode hybride.
- Mesurer aussi le **coût** (tokens, temps) : le SBFL est quasi gratuit une fois la couverture collectée.

