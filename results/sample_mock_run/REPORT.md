# Rapport de résultats – tests unitaires générés par IA

_Généré le 28/11/2026 21:19 – modèle : `mock:heuristic-v1` – moteur de mutation : `builtin`_

> ⚠️ **Exécution avec le moteur `mock` (heuristique, ce n'est PAS un LLM).** Ces chiffres valident la chaîne d'outils uniquement ; ils ne mesurent pas la qualité d'un modèle de langage. Relancez avec `--llm anthropic|openai|ollama` pour vos résultats de projet.

## 1. Synthèse avant / après renforcement

| Module | Fonctions de test | Cas de test | Couverture lignes | Couverture branches | **Mutation score** | Mutants survivants |
|---|---:|---:|---:|---:|---:|---:|
| `bank_account` | 6 → 12 | 18 → 420 | 81,8 % → 97,7 % | 55,6 % → 94,4 % | **56,2 % → 81,2 %** | 28 → 12 |
| `shopping_cart` | 9 → 13 | 25 → 631 | 76,6 % → 98,4 % | 53,8 % → 96,2 % | **50,0 % → 84,2 %** | 38 → 12 |
| `string_utils` | 5 → 8 | 15 → 283 | 85,7 % → 97,6 % | 72,7 % → 95,5 % | **61,2 % → 88,2 %** | 33 → 10 |
| `validators` | 4 → 5 | 12 → 41 | 74,5 % → 96,1 % | 59,4 % → 93,8 % | **50,4 % → 84,7 %** | 55 → 17 |

Moyenne des mutation scores : **54,5 % → 84,6 %** (couverture de lignes moyenne : 79,7 % → 97,5 %).

![Avant/après](chart.png)

## 2. Évolution itération par itération

L'itération 0 est la génération initiale ; les suivantes renvoient les mutants survivants à l'IA.

| Module | Itér. | Statut | Tests | 1er run en échec | Réparations | Élagués | Cov. lignes | Cov. branches | Mutation score | Survivants |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `bank_account` | 0 | ✅ acceptée | 18 | 3/18 (16,7 %) | 1 | 0 | 81,8 % | 55,6 % | 56,2 % | 28 |
| `bank_account` | 1 | ✅ acceptée | 96 | 5/96 (5,2 %) | 1 | 0 | 97,7 % | 94,4 % | 79,7 % | 13 |
| `bank_account` | 2 | ✅ acceptée | 216 | 0/216 (0,0 %) | 0 | 0 | 97,7 % | 94,4 % | 81,2 % | 12 |
| `bank_account` | 3 | ✅ acceptée | 420 | 0/420 (0,0 %) | 0 | 0 | 97,7 % | 94,4 % | 81,2 % | 12 |
| `shopping_cart` | 0 | ✅ acceptée | 25 | 1/25 (4,0 %) | 1 | 0 | 76,6 % | 53,8 % | 50,0 % | 38 |
| `shopping_cart` | 1 | ✅ acceptée | 144 | 9/144 (6,2 %) | 1 | 0 | 96,9 % | 92,3 % | 77,6 % | 17 |
| `shopping_cart` | 2 | ✅ acceptée | 325 | 0/325 (0,0 %) | 0 | 0 | 96,9 % | 92,3 % | 81,6 % | 14 |
| `shopping_cart` | 3 | ✅ acceptée | 631 | 0/631 (0,0 %) | 0 | 0 | 98,4 % | 96,2 % | 84,2 % | 12 |
| `string_utils` | 0 | ✅ acceptée | 15 | 1/15 (6,7 %) | 1 | 0 | 85,7 % | 72,7 % | 61,2 % | 33 |
| `string_utils` | 1 | ✅ acceptée | 67 | 8/67 (11,9 %) | 1 | 0 | 97,6 % | 95,5 % | 84,7 % | 13 |
| `string_utils` | 2 | ✅ acceptée | 147 | 3/147 (2,0 %) | 1 | 0 | 97,6 % | 95,5 % | 88,2 % | 10 |
| `string_utils` | 3 | ✅ acceptée | 283 | 0/283 (0,0 %) | 0 | 0 | 97,6 % | 95,5 % | 88,2 % | 10 |
| `validators` | 0 | ✅ acceptée | 12 | 1/12 (8,3 %) | 1 | 0 | 74,5 % | 59,4 % | 50,4 % | 55 |
| `validators` | 1 | ✅ acceptée | 41 | 4/41 (9,8 %) | 1 | 0 | 96,1 % | 93,8 % | 84,7 % | 17 |
| `validators` | 2 | ✅ acceptée | 41 | 0/41 (0,0 %) | 0 | 0 | 96,1 % | 93,8 % | 84,7 % | 17 |
| `validators` | 3 | ✅ acceptée | 41 | 0/41 (0,0 %) | 0 | 0 | 96,1 % | 93,8 % | 84,7 % | 17 |

## 3. Fiabilité de l'IA, coût et temps

Le **taux d'échec au premier run** mesure les tests générés qui échouent sur le code correct (valeur attendue halluciquée, mauvaise exception, import erroné…). C'est la métrique d'erreur directe de l'IA.

| Module | Appels LLM | Tokens (entrée / sortie) | Temps LLM | Réparations | Tests élagués | Écriture manuelle (estim.) | Correction humaine (estim.) | Temps machine (couv.+mutation) | **Gain humain estimé** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `bank_account` | 6 | 37 749 / 43 420 | 0 s | 2 | 0 | 48,0 min | 4,0 min | 1,1 min | **44,0 min** |
| `shopping_cart` | 6 | 45 445 / 56 895 | 0 s | 2 | 0 | 52,0 min | 4,0 min | 1,5 min | **48,0 min** |
| `string_utils` | 7 | 28 945 / 22 077 | 0 s | 3 | 0 | 32,0 min | 6,0 min | 1,3 min | **26,0 min** |
| `validators` | 6 | 17 185 / 6 914 | 0 s | 2 | 0 | 20,0 min | 4,0 min | 0,8 min | **16,0 min** |

_Gain humain estimé = écriture manuelle estimée − attente du LLM − correction humaine estimée. Hypothèses (à remplacer par vos propres mesures chronométrées) : 4,0 min pour écrire un test à la main, 2,0 min par test défectueux à corriger/valider. Le temps machine est indiqué mais n'est pas déduit._

## 4. Mutants survivants après renforcement (équivalents probables ou tests manquants)

### `bank_account` – 12 survivant(s)

| Mutant | Fonction | Ligne | Opérateur | Modification |
|---|---|---:|---|---|
| `bank_account:17:CRP:1` | `BankAccount.__init__` | 17 | CRP | `-    def __init__(self, owner: str, balance: float = 0.0, overdraft_limit: float = 0.0): ⏎ +    def __init__(s` |
| `bank_account:17:CRP:2` | `BankAccount.__init__` | 17 | CRP | `-    def __init__(self, owner: str, balance: float = 0.0, overdraft_limit: float = 0.0): ⏎ +    def __init__(s` |
| `bank_account:24:CRP:4` | `BankAccount.__init__` | 24 | CRP | `-            raise ValueError("owner is required") ⏎ +            raise ValueError(("XX" + "owner is required"` |
| `bank_account:26:CRP:8` | `BankAccount.__init__` | 26 | CRP | `-            raise ValueError("overdraft_limit must be >= 0") ⏎ +            raise ValueError(("XX" + "overdra` |
| `bank_account:38:CRP:15` | `BankAccount.deposit` | 38 | CRP | `-            raise ValueError("amount must be positive") ⏎ +            raise ValueError(("XX" + "amount must ` |
| `bank_account:51:CRP:24` | `BankAccount.withdraw` | 51 | CRP | `-            raise ValueError("amount must be positive") ⏎ +            raise ValueError(("XX" + "amount must ` |
| `bank_account:53:CRP:28` | `BankAccount.withdraw` | 53 | CRP | `-            raise InsufficientFundsError("insufficient funds") ⏎ +            raise InsufficientFundsError(("` |
| `bank_account:65:CRP:35` | `BankAccount.transfer` | 65 | CRP | `-            raise ValueError("cannot transfer to the same account") ⏎ +            raise ValueError(("XX" + "` |
| `bank_account:67:SDL:37` | `BankAccount.transfer` | 67 | SDL | `-        other.deposit(amount) ⏎ +        pass` |
| `bank_account:77:CRP:45` | `BankAccount.apply_interest` | 77 | CRP | `-            raise ValueError("rate must be between 0 and 1") ⏎ +            raise ValueError(("XX" + "rate mu` |
| `bank_account:85:CRP:59` | `BankAccount.statement` | 85 | CRP | `-    def statement(self, last: int = 5) -> list[str]: ⏎ +    def statement(self, last: int = 6) -> list[str]:` |
| `bank_account:92:CRP:63` | `BankAccount.statement` | 92 | CRP | `-            raise ValueError("last must be >= 1") ⏎ +            raise ValueError(("XX" + "last must be >= 1"` |

### `shopping_cart` – 12 survivant(s)

| Mutant | Fonction | Ligne | Opérateur | Modification |
|---|---|---:|---|---|
| `shopping_cart:8:CRP:2` | `<module>` | 8 | CRP | `-FREE_SHIPPING_THRESHOLD = 50.0 ⏎ +FREE_SHIPPING_THRESHOLD = 51.0` |
| `shopping_cart:18:CRP:7` | `Item` | 18 | CRP | `-    quantity: int = 1 ⏎ +    quantity: int = 2` |
| `shopping_cart:22:CRP:10` | `Item.subtotal` | 22 | CRP | `-        return round(self.unit_price * self.quantity, 2) ⏎ +        return round(self.unit_price * self.quant` |
| `shopping_cart:32:CRP:11` | `ShoppingCart.add` | 32 | CRP | `-    def add(self, name: str, unit_price: float, quantity: int = 1) -> None: ⏎ +    def add(self, name: str, u` |
| `shopping_cart:40:CRP:15` | `ShoppingCart.add` | 40 | CRP | `-            raise ValueError("unit_price must be >= 0") ⏎ +            raise ValueError(("XX" + "unit_price m` |
| `shopping_cart:42:CRP:19` | `ShoppingCart.add` | 42 | CRP | `-            raise ValueError("quantity must be >= 1") ⏎ +            raise ValueError(("XX" + "quantity must ` |
| `shopping_cart:61:CRP:29` | `ShoppingCart.remove` | 61 | CRP | `-            raise ValueError("quantity must be >= 1") ⏎ +            raise ValueError(("XX" + "quantity must ` |
| `shopping_cart:80:CRP:39` | `ShoppingCart.subtotal` | 80 | CRP | `-        return round(sum(item.subtotal for item in self.items.values()), 2) ⏎ +        return round(sum(item.` |
| `shopping_cart:99:CRP:63` | `ShoppingCart.discount` | 99 | CRP | `-        return round(volume_discount + coupon_discount, 2) ⏎ +        return round(volume_discount + coupon_d` |
| `shopping_cart:105:AOR:67` | `ShoppingCart.shipping` | 105 | AOR | `-        if self.subtotal() - self.discount() >= FREE_SHIPPING_THRESHOLD: ⏎ +        if self.subtotal() + self` |
| `shopping_cart:105:ROR:69` | `ShoppingCart.shipping` | 105 | ROR | `-        if self.subtotal() - self.discount() >= FREE_SHIPPING_THRESHOLD: ⏎ +        if self.subtotal() - self` |
| `shopping_cart:111:CRP:76` | `ShoppingCart.total` | 111 | CRP | `-        return round(self.subtotal() - self.discount() + self.shipping(), 2) ⏎ +        return round(self.sub` |

### `string_utils` – 10 survivant(s)

| Mutant | Fonction | Ligne | Opérateur | Modification |
|---|---|---:|---|---|
| `string_utils:9:CRP:1` | `slugify` | 9 | CRP | `-def slugify(text: str, max_length: int = 50) -> str: ⏎ +def slugify(text: str, max_length: int = 51) -> str:` |
| `string_utils:21:CRP:3` | `slugify` | 21 | CRP | `-        raise TypeError("text must be a string") ⏎ +        raise TypeError(("XX" + "text must be a string" +` |
| `string_utils:23:CRP:7` | `slugify` | 23 | CRP | `-        raise ValueError("max_length must be >= 1") ⏎ +        raise ValueError(("XX" + "max_length must be >` |
| `string_utils:26:CRP:17` | `slugify` | 26 | CRP | `-    slug = re.sub(r"[^a-z0-9]+", "-", ascii_text.lower()).strip("-") ⏎ +    slug = re.sub(r"[^a-z0-9]+", "-",` |
| `string_utils:27:ROR:19` | `slugify` | 27 | ROR | `-    if len(slug) > max_length: ⏎ +    if len(slug) >= max_length:` |
| `string_utils:28:CRP:21` | `slugify` | 28 | CRP | `-        slug = slug[:max_length].rstrip("-") ⏎ +        slug = slug[:max_length].rstrip(("XX" + "-" + "XX"))` |
| `string_utils:54:AOR:49` | `caesar_cipher` | 54 | AOR | `-            result.append(chr((ord(char) - ord("A") + shift) % 26 + ord("A"))) ⏎ +            result.append(c` |
| `string_utils:70:CRP:64` | `word_frequencies` | 70 | CRP | `-        raise ValueError("top must be >= 0") ⏎ +        raise ValueError(("XX" + "top must be >= 0" + "XX"))` |
| `string_utils:80:CRP:76` | `truncate` | 80 | CRP | `-def truncate(text: str, width: int, suffix: str = "...") -> str: ⏎ +def truncate(text: str, width: int, suffi` |
| `string_utils:88:CRP:79` | `truncate` | 88 | CRP | `-        raise ValueError("width is smaller than the suffix") ⏎ +        raise ValueError(("XX" + "width is sm` |

### `validators` – 17 survivant(s)

| Mutant | Fonction | Ligne | Opérateur | Modification |
|---|---|---:|---|---|
| `validators:16:ROR:3` | `is_valid_email` | 16 | ROR | `-    if len(address) > 254: ⏎ +    if len(address) >= 254:` |
| `validators:16:CRP:4` | `is_valid_email` | 16 | CRP | `-    if len(address) > 254: ⏎ +    if len(address) > 255:` |
| `validators:17:CRP:5` | `is_valid_email` | 17 | CRP | `-        return False ⏎ +        return True` |
| `validators:17:RVR:6` | `is_valid_email` | 17 | RVR | `-        return False ⏎ +        return None` |
| `validators:20:CRP:12` | `is_valid_email` | 20 | CRP | `-    local = address.split("@", 1)[0] ⏎ +    local = address.split(("XX" + "@" + "XX"), 1)[0]` |
| `validators:20:CRP:13` | `is_valid_email` | 20 | CRP | `-    local = address.split("@", 1)[0] ⏎ +    local = address.split("@", 2)[0]` |
| `validators:20:CRP:14` | `is_valid_email` | 20 | CRP | `-    local = address.split("@", 1)[0] ⏎ +    local = address.split("@", 1)[1]` |
| `validators:21:ROR:16` | `is_valid_email` | 21 | ROR | `-    if len(local) > 64: ⏎ +    if len(local) >= 64:` |
| `validators:21:CRP:17` | `is_valid_email` | 21 | CRP | `-    if len(local) > 64: ⏎ +    if len(local) > 65:` |
| `validators:22:CRP:18` | `is_valid_email` | 22 | CRP | `-        return False ⏎ +        return True` |
| `validators:22:RVR:19` | `is_valid_email` | 22 | RVR | `-        return False ⏎ +        return None` |
| `validators:35:ROR:25` | `password_strength` | 35 | ROR | `-    if len(password) >= 8: ⏎ +    if len(password) > 8:` |
| `validators:35:CRP:26` | `password_strength` | 35 | CRP | `-    if len(password) >= 8: ⏎ +    if len(password) >= 9:` |
| `validators:37:ROR:31` | `password_strength` | 37 | ROR | `-    if len(password) >= 12: ⏎ +    if len(password) > 12:` |
| `validators:37:CRP:32` | `password_strength` | 37 | CRP | `-    if len(password) >= 12: ⏎ +    if len(password) >= 13:` |

… et 2 autres (voir `validators/iter*/mutants.json`).

## 5. Fichiers produits

- `<module>/iterN/test_*.py` : suite de tests à chaque itération ; `<module>/final/` : suite retenue.
- `<module>/iterN/mutants.json` : statut de chaque mutant ; `metrics.json` : métriques de l'itération.
- `llm_calls.jsonl` : **tous** les prompts et réponses (traçabilité pour le rapport).
- `summary.csv` : tableau exploitable dans Excel / pandas.
