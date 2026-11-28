"""Moteur « mock » : NE EST PAS un LLM.

C'est un générateur heuristique déterministe qui imite le *protocole* d'un LLM
(mêmes rôles generate / repair / improve / localize, mêmes formats de sortie) afin de :
  * faire tourner et tester tout le pipeline sans clé d'API ni réseau ;
  * reproduire des résultats à l'identique (démos, intégration continue).

Fonctionnement : il analyse le module par AST, exécute le code cible pour obtenir des
valeurs attendues (tests de caractérisation), et « renforce » la suite sur les fonctions
où des mutants survivent. Il simule aussi des hallucinations (valeurs attendues fausses,
taux ``error_rate``) pour exercer la boucle de réparation.

⚠ Les chiffres obtenus avec ce moteur valident la CHAÎNE D'OUTILS, pas la qualité d'un LLM.
Pour vos résultats de projet, utilisez --llm anthropic | openai | ollama.
Le mock exécute le module cible dans le processus courant : n'utilisez que du code de confiance.
"""

from __future__ import annotations

import ast
import importlib
import json
import random
import re
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

from aitestgen.codeutil import function_ranges
from aitestgen.llm.base import LLMClient, LLMRequest, LLMResponse

LEVEL_CASES = {1: 3, 2: 16, 3: 36, 4: 70}


# ------------------------------------------------------------------ analyse du module
@dataclass
class Param:
    name: str
    annotation: str
    default: str | None


@dataclass
class Callable_:
    key: str                 # "slugify" | "BankAccount.deposit" | "BankAccount.__init__"
    cls: str | None
    name: str
    params: list[Param]
    is_property: bool = False
    consts: list = field(default_factory=list)


@dataclass
class ModuleInfo:
    funcs: list[Callable_]
    classes: dict[str, list[Param]]            # nom -> paramètres du constructeur
    exports: list[str]                         # noms publics à importer


def _params(args: ast.arguments, skip_self: bool) -> list[Param]:
    out = []
    pos = args.posonlyargs + args.args
    defaults = [None] * (len(pos) - len(args.defaults)) + list(args.defaults)
    for a, d in zip(pos, defaults):
        if skip_self and a.arg in ("self", "cls"):
            continue
        out.append(Param(a.arg, ast.unparse(a.annotation) if a.annotation else "",
                         ast.unparse(d) if d is not None else None))
    return out


def _consts(node: ast.AST) -> list:
    values = []
    for n in ast.walk(node):
        if isinstance(n, ast.Constant) and not isinstance(n.value, (bool, type(None), bytes)):
            values.append(n.value)
    return values


def analyse(source: str) -> ModuleInfo:
    tree = ast.parse(source)
    funcs: list[Callable_] = []
    classes: dict[str, list[Param]] = {}
    exports: list[str] = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and not node.name.startswith("_"):
            funcs.append(Callable_(node.name, None, node.name, _params(node.args, False), consts=_consts(node)))
            exports.append(node.name)
        elif isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
            exports.append(node.name)
            init = next((n for n in node.body if isinstance(n, ast.FunctionDef) and n.name == "__init__"), None)
            is_dc = any("dataclass" in ast.unparse(d) for d in node.decorator_list)
            if init is not None:
                ctor = _params(init.args, True)
                funcs.append(Callable_(f"{node.name}.__init__", node.name, "__init__", ctor, consts=_consts(init)))
            elif is_dc:
                ctor = [Param(n.target.id, ast.unparse(n.annotation),
                              ast.unparse(n.value) if n.value is not None else None)
                        for n in node.body if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name)]
                funcs.append(Callable_(f"{node.name}.__init__", node.name, "__init__", ctor))
            else:
                ctor = []
            classes[node.name] = ctor
            for m in node.body:
                if isinstance(m, ast.FunctionDef) and not m.name.startswith("_"):
                    prop = any(isinstance(d, ast.Name) and d.id == "property" for d in m.decorator_list)
                    funcs.append(Callable_(f"{node.name}.{m.name}", node.name, m.name,
                                           _params(m.args, True), is_property=prop, consts=_consts(m)))
    return ModuleInfo(funcs, classes, exports)


# ------------------------------------------------------------------ échantillons d'entrées
BASE_INTS = [0, 1, 2, 5, 10, -1, 100]
BASE_FLOATS = [0.0, 1.0, 2.5, 10.0, -1.0, 100.0]
BASE_STRS = ["", "a", "Hello World", "Hello, World!", "  Spaced   out  ", "Été à Paris", "abcba", "x" * 12]
NAME_HINTS = {
    "email": ["'john.doe@example.com'", "'bad'", "'a@b'", "'x@y.org'", "'a@b.c'", "'user@sub.domain.fr'"],
    "address": ["'john.doe@example.com'", "'bad'", "'a@b'", "'x@y.org'", "'a@b.c'"],
    "password": ["''", "'abc'", "'abcdefgh'", "'Abcdefg1'", "'Abcdefg1!'", "'Abcdefghijk1!'", "'ABCDEFGH'", "'12345678'"],
    "number": ["'4539 5787 6362 1486'", "'79927398713'", "'1234'", "''", "'12a4'", "'0'", "'18'", "'59'"],
    "code": ["'SAVE10'", "'save20'", "'NOPE'", "' SAVE10 '"],
    "owner": ["'alice'", "''", "'bob'"],
    "name": ["'apple'", "'pear'", "'kiwi'"],
    "suffix": ["'...'", "'~'", "''", "'..'"],
    "rate": ["0.0", "0.05", "0.5", "1.0", "-0.1", "1.1"],
    "amount": ["1.0", "10.0", "50.0", "0.0", "-5.0", "1000.0", "100.0"],
    "price": ["0.0", "1.0", "9.99", "25.0", "50.0", "100.0", "-1.0"],
    "quantity": ["1", "2", "3", "0", "-1", "10"],
}
DOMAIN_HINTS = {  # sous-chaînes du nom de fonction -> valeurs pour les paramètres str
    "duration": ["'1h30m'", "'45s'", "'2d'", "'1d2h3m4s'", "' 5m '", "'1h'", "'bad'", "''", "'10x'", "'3m 5s'"],
    "slug": ["'Hello World'", "'  Été à Paris !! '", "'a--b__c'", "'---'", "'x' * 60", "'Déjà vu'"],
    "palindrome": ["'Level'", "'A man, a plan, a canal: Panama'", "'abc'", "''", "'ab'", "'été'"],
    "caesar": ["'abc xyz'", "'Hello, World!'", "'ZzAa'", "''"],
    "word": ["'the cat and the hat and THE bat'", "\"it's it's a dog's\"", "''", "'b a b a c'"],
    "trunc": ["'abcdefghij'", "'short'", "'exactly10!'", "''"],
}


def _lit(v) -> str:
    return repr(v)


def _kind(p: Param, classes: dict) -> tuple[str, bool]:
    a = p.annotation.replace("'", "").replace('"', "")
    optional = "None" in a
    base = a.replace("| None", "").replace("None |", "").replace("Optional[", "").strip()
    if base.startswith(("list", "List")):
        return "list", optional
    if base.startswith(("dict", "Dict")):
        return "dict", optional
    if base in classes:
        return "obj:" + base, optional
    if "bool" in base:
        return "bool", optional
    if "float" in base:
        return "float", optional
    if "int" in base:
        return "int", optional
    if "str" in base:
        return "str", optional
    if p.default is not None:
        try:
            v = ast.literal_eval(p.default)
            return {bool: "bool", int: "int", float: "float", str: "str"}.get(type(v), "any"), optional
        except (ValueError, SyntaxError):
            pass
    return "any", optional


def _dedupe(seq):
    seen, out = set(), []
    for x in seq:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out


def _pool(p: Param, fn: Callable_, info: ModuleInfo, depth: int = 0) -> list[str]:
    kind, optional = _kind(p, info.classes)
    pool: list[str] = []
    if p.default is not None:
        pool.append(p.default)
    pool += NAME_HINTS.get(p.name, [])
    if kind.startswith("obj:"):
        cls = kind[4:]
        ctor = info.classes[cls]
        if depth == 0:
            variants = [[_pool(c, fn, info, 1)[i % max(1, len(_pool(c, fn, info, 1)))] for c in ctor] for i in (0, 1, 2)]
        else:
            variants = [[]]
        pool += _dedupe(f"{cls}({', '.join(v)})" for v in variants)
    elif kind in ("int", "float"):
        harvested = [c for c in fn.consts if isinstance(c, (int, float)) and not isinstance(c, bool)]
        for c in harvested:
            for d in (-1, 0, 1):
                v = c + d
                pool.append(_lit(float(v) if kind == "float" else int(v)))
        pool += [_lit(float(v) if kind == "float" else v) for v in (BASE_FLOATS if kind == "float" else BASE_INTS)]
    elif kind == "str":
        for key, vals in DOMAIN_HINTS.items():
            if key in fn.name.lower():
                pool += vals
        pool += [_lit(c) for c in fn.consts if isinstance(c, str) and 0 < len(c) <= 20 and "\n" not in c][:4]
        if p.name not in NAME_HINTS:
            pool += [_lit(s) for s in BASE_STRS]
    elif kind == "bool":
        pool += ["True", "False"]
    elif kind == "list":
        pool += ["[]", "[1, 2, 3]", "['a', 'b']"]
    elif kind == "dict":
        pool += ["{}", "{'a': 1}"]
    else:
        pool += [_lit(v) for v in (0, 1, 5, "a", "Hello World", 2.5)]
    if optional and p.default is None:
        pool.append("None")
    return _dedupe(pool)[:14]


# ------------------------------------------------------------------ exécution (vérité terrain)
@dataclass
class Outcome:
    exc_type: str | None = None
    exc_msg: str = ""
    result: str | None = None     # texte de l'assertion de valeur (déjà échappé)
    state: str | None = None


def _literal_ok(v) -> bool:
    try:
        return ast.literal_eval(repr(v)) == v
    except Exception:  # noqa: BLE001
        return False


def _describe(v) -> str | None:
    """Retourne l'expression Python à comparer, ou None si non déterministe."""
    if _literal_ok(v):
        return repr(v)
    r = repr(v)
    if " at 0x" in r:
        return None
    return f"@repr:{r}"


@dataclass
class Case:
    ctor: tuple
    setup: list
    args: tuple
    outcome: Outcome
    poisoned: bool = False


class SuiteState:
    def __init__(self, module_name: str, info: ModuleInfo):
        self.module_name = module_name
        self.info = info
        self.levels: dict[str, int] = {}
        self.repaired: set[str] = set()
        self.cases: dict[str, list[Case]] = {}
        self.test_names: dict[str, str] = {}


def _load_namespace(src_root: str, module_name: str) -> dict:
    sys.path.insert(0, src_root)
    previous = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        for name in [m for m in sys.modules if m == module_name or m.startswith(module_name + ".")]:
            del sys.modules[name]
        mod = importlib.import_module(module_name)
        return mod.__dict__
    finally:
        sys.dont_write_bytecode = previous
        sys.path.remove(src_root)


def _perturb(text: str) -> str:
    """Corrompt une valeur attendue (simule une hallucination du LLM)."""
    try:
        v = ast.literal_eval(text)
    except Exception:  # noqa: BLE001
        return text + "0"
    if isinstance(v, bool):
        return repr(not v)
    if isinstance(v, int):
        return repr(v + 1)
    if isinstance(v, float):
        return repr(round(v + 0.5, 2))
    if isinstance(v, str):
        return repr(v + "!")
    if isinstance(v, list):
        return repr(v + [0]) if v else "[0]"
    if isinstance(v, tuple):
        return repr(v + (0,))
    if isinstance(v, dict):
        return repr({**v, "x": 0})
    return text


# ------------------------------------------------------------------ le « LLM »
class MockLLM(LLMClient):
    name = "mock"
    model = "heuristic-v1"

    def __init__(self, seed: int = 0, error_rate: float = 0.15):
        self.seed = seed
        self.error_rate = error_rate
        self.suites: dict[str, SuiteState] = {}

    # -- API publique
    def complete(self, request: LLMRequest) -> LLMResponse:
        t0 = time.time()
        ctx = request.context
        role = request.role
        if role == "generate":
            text = self._generate(ctx)
        elif role == "repair":
            text = self._repair(ctx)
        elif role == "improve":
            text = self._improve(ctx)
        elif role == "localize":
            text = self._localize(ctx)
        else:
            raise ValueError(f"rôle inconnu : {role}")
        return LLMResponse(text=text, input_tokens=len(request.user) // 4,
                           output_tokens=len(text) // 4, latency_s=time.time() - t0, model=self.model)

    # -- rôles
    def _state(self, ctx: dict) -> tuple[SuiteState, dict]:
        name = ctx["module_name"]
        state = self.suites.get(name)
        if state is None or ctx.get("reset"):
            state = SuiteState(name, analyse(ctx["source"]))
            self.suites[name] = state
        ns = _load_namespace(str(ctx["src_root"]), name)
        return state, ns

    def _generate(self, ctx: dict) -> str:
        state, ns = self._state({**ctx, "reset": True})
        for fn in state.info.funcs:
            state.levels[fn.key] = 1
            state.cases[fn.key] = self._make_cases(state, ns, fn, 1)
        return self._render(state)

    def _repair(self, ctx: dict) -> str:
        state, ns = self._state(ctx)
        failing = {re.split(r"[\[\s]", n.split("::")[-1])[0] for n in ctx.get("failed_tests", [])}
        keys = {state.test_names[t] for t in failing if t in state.test_names}
        if not keys:  # erreur non attribuable : on régénère tout sans hallucination
            keys = set(state.cases)
        state.repaired |= keys
        for key in keys:
            fn = next(f for f in state.info.funcs if f.key == key)
            state.cases[key] = self._make_cases(state, ns, fn, state.levels[key])
        return self._render(state)

    def _improve(self, ctx: dict) -> str:
        state, ns = self._state(ctx)
        targets = {s["function"] for s in ctx.get("survivors", [])}
        all_keys = {f.key for f in state.info.funcs}
        keys = set()
        for t in targets:
            if t in all_keys:
                keys.add(t)
            elif t.split(".")[0] in state.info.classes:  # fonction imbriquée / classe -> toutes ses méthodes
                keys |= {k for k in all_keys if k.startswith(t.split(".")[0] + ".")}
            else:                                          # code au niveau module -> tout renforcer
                keys |= all_keys
        for key in keys:
            fn = next(f for f in state.info.funcs if f.key == key)
            state.levels[key] = min(state.levels[key] + 1, max(LEVEL_CASES))
            state.cases[key] = self._make_cases(state, ns, fn, state.levels[key])
        return self._render(state)

    def _localize(self, ctx: dict) -> str:
        source = ctx["source"]
        module_file = Path(ctx["module_file"]).name
        ranked: list[int] = []
        for f in ctx.get("failing", []):
            for fr in reversed(f.get("frames", [])):
                if Path(fr["path"]).name == module_file and fr["line"] not in ranked:
                    ranked.append(fr["line"])
        if not ranked:  # repli : fonctions citées dans les tests en échec
            text = " ".join(f["test"] + " " + f.get("message", "") for f in ctx.get("failing", []))
            for qn, start, end in function_ranges(source):
                short = qn.split(".")[-1]
                if short in text or qn.replace(".", "_") in text:
                    ranked += [ln for ln in range(start + 1, end + 1) if ln not in ranked]
        suspects = [{"line": ln, "reason": "heuristic baseline (mock)"} for ln in ranked[:10]]
        return "```json\n" + json.dumps({"suspects": suspects}) + "\n```"

    # -- génération de cas
    def _make_cases(self, state: SuiteState, ns: dict, fn: Callable_, level: int) -> list[Case]:
        info = state.info
        n = LEVEL_CASES[level]
        rng = random.Random(f"{self.seed}-{fn.key}")
        prng = random.Random(f"poison-{self.seed}-{fn.key}-{level}")
        ctor_params = info.classes.get(fn.cls, []) if fn.cls else []
        if fn.name == "__init__":
            ctor_params, params = [], fn.params
        else:
            params = fn.params
        ctor_pools = [_pool(p, fn, info) for p in ctor_params]
        arg_pools = [_pool(p, fn, info) for p in params]
        others = [f for f in info.funcs if fn.cls and fn.name != "__init__" and f.cls == fn.cls
                  and f.name != "__init__" and not f.is_property and f.key != fn.key]
        other_pools = {f.key: [_pool(p, f, info) for p in f.params] for f in others}

        cases: list[Case] = []
        seen: set[str] = set()
        exc_budget = int(n * 0.4) if level > 1 else 0
        exc_count = 0
        tries = 0
        while len(cases) < n and tries < n * 40:
            tries += 1
            first = tries == 1
            pick = (lambda pool: pool[0]) if first else rng.choice
            ctor = tuple(pick(p) for p in ctor_pools)
            args = tuple(pick(p) for p in arg_pools)
            setup = []
            if others and not first and rng.random() < 0.65:
                for _ in range(rng.randint(1, 3)):
                    o = rng.choice(others)
                    setup.append((o.name, tuple(rng.choice(p) for p in other_pools[o.key])))
            sig = repr((ctor, setup, args))
            if sig in seen:
                continue
            seen.add(sig)
            outcome = self._execute(ns, fn, ctor, setup, args, level)
            if outcome is None:
                continue
            if outcome.exc_type:
                if level == 1 or exc_count >= exc_budget:
                    continue
                exc_count += 1
            case = Case(ctor, setup, args, outcome)
            if (prng.random() < self.error_rate and fn.key not in state.repaired
                    and outcome.result is not None and not outcome.result.startswith("@")):
                case.outcome = Outcome(result=_perturb(outcome.result), state=outcome.state)
                case.poisoned = True
            cases.append(case)
        return cases

    def _execute(self, ns: dict, fn: Callable_, ctor, setup, args, level: int) -> Outcome | None:
        # Les expressions d'arguments sont évaluées HORS du bloc « appel » : un argument invalide
        # (ex. objet mal construit) écarte le cas au lieu d'être pris pour une exception testée.
        try:
            ctor_v = [eval(e, ns) for e in ctor]
            setup_v = [(n, [eval(e, ns) for e in a]) for n, a in setup]
            args_v = [eval(e, ns) for e in args]
            obj = None
            if fn.cls and fn.name != "__init__":
                obj = ns[fn.cls](*ctor_v)
                for name, a in setup_v:
                    getattr(obj, name)(*a)
        except Exception:  # noqa: BLE001 - préparation invalide : on écarte le cas
            return None
        try:
            if fn.name == "__init__":
                obj = ns[fn.cls](*args_v)
                value = None
            elif fn.is_property:
                value = getattr(obj, fn.name)
            elif fn.cls:
                value = getattr(obj, fn.name)(*args_v)
            else:
                value = ns[fn.name](*args_v)
        except Exception as exc:  # noqa: BLE001
            return Outcome(exc_type=type(exc).__name__, exc_msg=str(exc))
        out = Outcome()
        if fn.name != "__init__":
            out.result = _describe(value)
        if obj is not None and level >= 2:
            try:
                out.state = _describe(dict(vars(obj)))
            except TypeError:
                pass
        if out.result is None and out.state is None and fn.name != "__init__":
            out.result = f"@type:{type(value).__name__}"
        return out

    # -- rendu du fichier de tests
    def _render(self, state: SuiteState) -> str:
        info = state.info
        lines = [
            '"""Tests générés par le moteur heuristique « mock » (pas un LLM)."""',
            "import re",
            "",
            "import pytest",
            "",
            f"from {state.module_name} import (",
            *[f"    {n}," for n in sorted(set(info.exports))],
            ")",
            "",
        ]
        state.test_names.clear()
        for fn in info.funcs:
            cases = state.cases.get(fn.key, [])
            if not cases:
                continue
            base = "test_" + fn.key.replace(".", "_").replace("__init__", "init")
            values = [c for c in cases if not c.outcome.exc_type]
            raises = [c for c in cases if c.outcome.exc_type]
            level = state.levels[fn.key]
            if values:
                lines += self._render_values(base + "_values", fn, values)
                state.test_names[base + "_values"] = fn.key
            if raises:
                lines += self._render_raises(base + "_raises", fn, raises, level)
                state.test_names[base + "_raises"] = fn.key
        return "```python\n" + "\n".join(lines) + "\n```\n"

    @staticmethod
    def _expect_expr(text: str | None) -> str:
        if text is None:
            return "None"
        if text.startswith("@repr:"):
            return repr(text[6:])
        if text.startswith("@type:"):
            return repr(text[6:])
        return text

    def _render_values(self, test_name: str, fn: Callable_, cases: list[Case]) -> list[str]:
        is_method = fn.cls is not None and fn.name != "__init__"
        is_init = fn.name == "__init__"
        out = ["", f"@pytest.mark.parametrize(\"ctor, setup, args, expected, state\", ["]
        for i, c in enumerate(cases):
            res = c.outcome.result
            kind = "value"
            if res is not None and res.startswith("@repr:"):
                kind = "repr"
            elif res is not None and res.startswith("@type:"):
                kind = "type"
            state = repr(c.outcome.state[6:]) if c.outcome.state and c.outcome.state.startswith("@repr:") \
                else (repr(c.outcome.state) if c.outcome.state else "None")
            tup = lambda items: "(" + "".join(f"{x}, " for x in items) + ")"  # noqa: E731
            setup = "[" + ", ".join(f"({n!r}, {tup(a)})" for n, a in c.setup) + "]"
            out.append(
                f"    pytest.param({tup(c.ctor)}, {setup}, {tup(c.args)}, "
                f"({kind!r}, {self._expect_expr(res)}), {state}, id=\"c{i}\"),"
            )
        out.append("])")
        out.append(f"def {test_name}(ctor, setup, args, expected, state):")
        if is_init:
            call = f"obj = {fn.cls}(*args)\n    result = None"
        elif is_method:
            ctor_call = f"{fn.cls}(*ctor)"
            access = f"obj.{fn.name}" if fn.is_property else f"obj.{fn.name}(*args)"
            call = (f"obj = {ctor_call}\n    for name, a in setup:\n        getattr(obj, name)(*a)\n"
                    f"    result = {access}")
        else:
            call = f"obj = None\n    result = {fn.name}(*args)"
        out.append("    " + call)
        out += [
            "    kind, want = expected",
            "    if kind == 'value':",
            "        assert result == want",
            "    elif kind == 'repr':",
            "        assert repr(result) == want",
            "    elif kind == 'type':",
            "        assert type(result).__name__ == want",
            "    if state is not None:",
            "        assert repr(vars(obj)) == state",
        ]
        return out

    def _render_raises(self, test_name: str, fn: Callable_, cases: list[Case], level: int) -> list[str]:
        is_method = fn.cls is not None and fn.name != "__init__"
        out = ["", "@pytest.mark.parametrize(\"ctor, setup, args, exc, message\", ["]
        tup = lambda items: "(" + "".join(f"{x}, " for x in items) + ")"  # noqa: E731
        for i, c in enumerate(cases):
            setup = "[" + ", ".join(f"({n!r}, {tup(a)})" for n, a in c.setup) + "]"
            out.append(f"    pytest.param({tup(c.ctor)}, {setup}, {tup(c.args)}, "
                       f"{c.outcome.exc_type}, {c.outcome.exc_msg!r}, id=\"c{i}\"),")
        out.append("])")
        out.append(f"def {test_name}(ctor, setup, args, exc, message):")
        if fn.name == "__init__":
            body = [f"    with pytest.raises(exc, match=re.escape(message)):", f"        {fn.cls}(*args)"]
        elif is_method:
            body = [f"    obj = {fn.cls}(*ctor)", "    for name, a in setup:", "        getattr(obj, name)(*a)",
                    "    with pytest.raises(exc, match=re.escape(message)):",
                    f"        obj.{fn.name}(*args)"]
        else:
            body = ["    with pytest.raises(exc, match=re.escape(message)):", f"        {fn.name}(*args)"]
        return out + body
