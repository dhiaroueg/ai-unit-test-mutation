"""Génération de mutants par transformation textuelle guidée par l'AST.

Pourquoi un moteur maison en plus de mutmut ?
  * portable (Windows inclus : mutmut 3 exige Linux/macOS/WSL) ;
  * rapide et sans configuration ;
  * produit des mutants « lisibles » (diff d'une seule ligne, numéros de ligne
    inchangés) directement réinjectables dans un prompt.

Les mutants sont obtenus en remplaçant un fragment *exact* du source (positions
de l'AST), pas en re-générant le code avec ``ast.unparse`` : formats, commentaires
et numéros de ligne restent intacts.

Opérateurs (noms inspirés de la littérature) :
  AOR  remplacement d'opérateur arithmétique   (+ -> -, * -> /, ...)
  ROR  remplacement d'opérateur relationnel    (< -> <=, == -> !=, in -> not in, ...)
  LCR  remplacement d'opérateur logique        (and <-> or)
  UOI  suppression de la négation              (not x -> x)
  CRP  remplacement de constante               (3 -> 4, True -> False, "a" -> "XXaXX")
  RVR  remplacement de valeur de retour        (return x -> return None)
  SDL  suppression d'instruction               (x = f() -> pass)

Une ligne se terminant par ``# pragma: no mutate`` n'est jamais mutée.
"""

from __future__ import annotations

import ast
import difflib
import re
from dataclasses import dataclass, field

NO_MUTATE = "pragma: no mutate"

_ARITH = {
    ast.Add: (r"\+(?!=)", ["-"]),
    ast.Sub: (r"-(?!=)", ["+"]),
    ast.Mult: (r"\*(?!\*|=)", ["/"]),
    ast.Div: (r"(?<!/)/(?![/=])", ["*"]),
    ast.FloorDiv: (r"//(?!=)", ["/"]),
    ast.Mod: (r"%(?!=)", ["*"]),
    ast.Pow: (r"\*\*(?!=)", ["*"]),
}
_AUG = {
    ast.Add: (r"\+=", "-="),
    ast.Sub: (r"-=", "+="),
    ast.Mult: (r"\*=", "/="),
    ast.Div: (r"/=", "*="),
    ast.FloorDiv: (r"//=", "/="),
    ast.Mod: (r"%=", "*="),
}
_CMP = {
    ast.Eq: (r"==", ["!="]),
    ast.NotEq: (r"!=", ["=="]),
    ast.Lt: (r"<(?![<=])", ["<=", ">="]),
    ast.LtE: (r"<=", ["<", ">"]),
    ast.Gt: (r">(?![>=])", [">=", "<="]),
    ast.GtE: (r">=", [">", "<"]),
    ast.Is: (r"\bis\b(?!\s+not\b)", ["is not"]),
    ast.IsNot: (r"\bis\s+not\b", ["is"]),
    ast.In: (r"\bin\b", ["not in"]),
    ast.NotIn: (r"\bnot\s+in\b", ["in"]),
}


@dataclass
class Mutant:
    id: str
    operator: str
    line: int
    end_line: int
    function: str
    original: str          # fragment remplacé
    replacement: str       # fragment inséré
    diff: str              # diff unifié compact (lignes modifiées uniquement)
    mutated_source: str = field(repr=False, default="")

    def to_dict(self, with_source: bool = False) -> dict:
        d = {
            "id": self.id, "operator": self.operator, "line": self.line,
            "end_line": self.end_line, "function": self.function,
            "original": self.original, "replacement": self.replacement, "diff": self.diff,
        }
        if with_source:
            d["mutated_source"] = self.mutated_source
        return d


@dataclass
class _Site:
    operator: str
    start: int
    end: int
    replacement: str
    line: int
    end_line: int
    function: str


class _Collector(ast.NodeVisitor):
    def __init__(self, src: bytes, skip_lines: set[int]):
        self.src = src
        self.skip = skip_lines
        self.sites: list[_Site] = []
        self.scope: list[str] = []
        self.in_func = 0
        self.line_start = [0]
        for line in src.splitlines(keepends=True):
            self.line_start.append(self.line_start[-1] + len(line))

    # -- outils de position (col_offset est exprimé en octets UTF-8) --
    def off(self, lineno: int, col: int) -> int:
        return self.line_start[lineno - 1] + col

    def span(self, node: ast.AST) -> tuple[int, int]:
        return (self.off(node.lineno, node.col_offset), self.off(node.end_lineno, node.end_col_offset))

    def func(self) -> str:
        names = [n for n in self.scope]
        return ".".join(names) if names else "<module>"

    def add(self, operator: str, start: int, end: int, repl: str, node: ast.AST) -> None:
        if node.lineno in self.skip:
            return
        self.sites.append(_Site(operator, start, end, repl, node.lineno, node.end_lineno or node.lineno, self.func()))

    def find_token(self, lo: int, hi: int, pattern: str) -> tuple[int, int] | None:
        segment = self.src[lo:hi].decode("utf-8", "replace")
        # Retire les commentaires éventuels de la zone de recherche
        m = re.search(pattern, segment)
        if not m:
            return None
        prefix = len(segment[: m.start()].encode("utf-8"))
        length = len(segment[m.start(): m.end()].encode("utf-8"))
        return lo + prefix, lo + prefix + length

    # -- visites --
    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self.scope.append(node.name)
        self.in_func += 1
        for default in node.args.defaults + [d for d in node.args.kw_defaults if d is not None]:
            self.visit(default)
        for stmt in node.body:
            self.visit(stmt)
        self.in_func -= 1
        self.scope.pop()

    visit_AsyncFunctionDef = visit_FunctionDef  # type: ignore[assignment]

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        self.scope.append(node.name)
        for stmt in node.body:
            self.visit(stmt)
        self.scope.pop()

    def visit_If(self, node: ast.If) -> None:
        # on ignore le bloc  if __name__ == "__main__":
        t = node.test
        if (isinstance(t, ast.Compare) and isinstance(t.left, ast.Name) and t.left.id == "__name__"):
            return
        self.generic_visit(node)

    def visit_AnnAssign(self, node: ast.AnnAssign) -> None:
        if node.value is not None:
            self.visit(node.value)

    def visit_JoinedStr(self, node: ast.JoinedStr) -> None:
        return  # f-strings : on ne mute pas les morceaux littéraux

    def visit_Expr(self, node: ast.Expr) -> None:
        if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            return  # docstring
        if self.in_func and isinstance(node.value, ast.Call):
            s, e = self.span(node)
            self.add("SDL", s, e, "pass", node)
        self.generic_visit(node)

    def visit_Assign(self, node: ast.Assign) -> None:
        if self.in_func:
            s, e = self.span(node)
            self.add("SDL", s, e, "pass", node)
        self.generic_visit(node)

    def visit_AugAssign(self, node: ast.AugAssign) -> None:
        if self.in_func:
            s, e = self.span(node)
            self.add("SDL", s, e, "pass", node)
        spec = _AUG.get(type(node.op))
        if spec:
            lo = self.off(node.target.end_lineno, node.target.end_col_offset)
            hi = self.off(node.value.lineno, node.value.col_offset)
            tok = self.find_token(lo, hi, spec[0])
            if tok:
                self.add("AOR", tok[0], tok[1], spec[1], node)
        self.visit(node.value)

    def visit_Return(self, node: ast.Return) -> None:
        v = node.value
        if v is not None and not (isinstance(v, ast.Constant) and v.value is None):
            s, e = self.span(v)
            self.add("RVR", s, e, "None", node)
        self.generic_visit(node)

    def visit_BinOp(self, node: ast.BinOp) -> None:
        spec = _ARITH.get(type(node.op))
        if spec:
            lo = self.off(node.left.end_lineno, node.left.end_col_offset)
            hi = self.off(node.right.lineno, node.right.col_offset)
            tok = self.find_token(lo, hi, spec[0])
            if tok:
                for repl in spec[1]:
                    self.add("AOR", tok[0], tok[1], repl, node)
        self.generic_visit(node)

    def visit_Compare(self, node: ast.Compare) -> None:
        left = node.left
        for op, right in zip(node.ops, node.comparators):
            spec = _CMP.get(type(op))
            if spec:
                lo = self.off(left.end_lineno, left.end_col_offset)
                hi = self.off(right.lineno, right.col_offset)
                tok = self.find_token(lo, hi, spec[0])
                if tok:
                    for repl in spec[1]:
                        self.add("ROR", tok[0], tok[1], repl, node)
            left = right
        self.generic_visit(node)

    def visit_BoolOp(self, node: ast.BoolOp) -> None:
        word, other = ("and", "or") if isinstance(node.op, ast.And) else ("or", "and")
        for a, b in zip(node.values, node.values[1:]):
            lo = self.off(a.end_lineno, a.end_col_offset)
            hi = self.off(b.lineno, b.col_offset)
            tok = self.find_token(lo, hi, rf"\b{word}\b")
            if tok:
                self.add("LCR", tok[0], tok[1], other, node)
        self.generic_visit(node)

    def visit_UnaryOp(self, node: ast.UnaryOp) -> None:
        if isinstance(node.op, ast.Not):
            s = self.off(node.lineno, node.col_offset)
            self.add("UOI", s, s + 3, "", node)
        self.generic_visit(node)

    def visit_Constant(self, node: ast.Constant) -> None:
        v = node.value
        s, e = self.span(node)
        if isinstance(v, bool):
            self.add("CRP", s, e, "False" if v else "True", node)
        elif isinstance(v, int):
            self.add("CRP", s, e, str(v + 1), node)
        elif isinstance(v, float):
            self.add("CRP", s, e, repr(v + 1.0), node)
        elif isinstance(v, str):
            seg = self.src[s:e].decode("utf-8", "replace")
            if v == "":
                self.add("CRP", s, e, '"XX"', node)
            elif not re.match(r"(?i)^[rbfu]*['\"]", seg):
                return
            else:
                self.add("CRP", s, e, f'("XX" + {seg} + "XX")', node)


def _pragma_lines(source: str) -> set[int]:
    return {i for i, line in enumerate(source.splitlines(), 1) if NO_MUTATE in line}


def _compact_diff(original: str, mutated: str) -> str:
    diff = difflib.unified_diff(
        original.splitlines(), mutated.splitlines(), lineterm="", n=0
    )
    lines = [ln for ln in diff if not ln.startswith(("---", "+++", "@@"))]
    return "\n".join(lines)


def generate_mutants(source: str, module_label: str = "module") -> list[Mutant]:
    """Génère tous les mutants *compilables* de ``source``, dans l'ordre du fichier."""
    tree = ast.parse(source)
    src = source.encode("utf-8")
    collector = _Collector(src, _pragma_lines(source))
    collector.visit(tree)

    mutants: list[Mutant] = []
    seen: set[str] = set()
    for site in sorted(collector.sites, key=lambda s: (s.line, s.start, s.operator, s.replacement)):
        new_src = (src[: site.start] + site.replacement.encode("utf-8") + src[site.end:]).decode("utf-8")
        if new_src == source or new_src in seen:
            continue
        try:
            compile(new_src, module_label, "exec")
        except (SyntaxError, ValueError):
            continue  # mutant « mort-né » (syntaxiquement invalide)
        seen.add(new_src)
        mutants.append(
            Mutant(
                id=f"{module_label}:{site.line}:{site.operator}:{len(mutants) + 1}",
                operator=site.operator,
                line=site.line,
                end_line=site.end_line,
                function=site.function,
                original=src[site.start: site.end].decode("utf-8", "replace"),
                replacement=site.replacement,
                diff=_compact_diff(source, new_src),
                mutated_source=new_src,
            )
        )
    return mutants
