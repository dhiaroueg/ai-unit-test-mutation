"""Petits utilitaires autour du code Python et des réponses de LLM."""

from __future__ import annotations

import ast
import json
import re

_FENCE_RE = re.compile(r"```(?:python|py|json)?[ \t]*\n(.*?)```", re.DOTALL | re.IGNORECASE)


def extract_code(text: str) -> str | None:
    """Extrait le bloc de code Python d'une réponse de LLM.

    Prend le plus grand bloc délimité par ``` ; à défaut, si le texte entier se
    parse comme du Python, le renvoie tel quel. Renvoie ``None`` sinon.
    """
    blocks = _FENCE_RE.findall(text)
    if blocks:
        return max(blocks, key=len).strip("\n") + "\n"
    # Bloc non fermé (réponse tronquée) : on tente de récupérer ce qui suit l'ouverture
    m = re.search(r"```(?:python|py)?[ \t]*\n(.*)$", text, re.DOTALL | re.IGNORECASE)
    if m:
        return m.group(1).strip("\n") + "\n"
    try:
        ast.parse(text)
        return text if text.endswith("\n") else text + "\n"
    except SyntaxError:
        return None


def extract_json(text: str) -> object | None:
    """Extrait le premier objet/tableau JSON valide d'une réponse de LLM."""
    candidates = [m for m in _FENCE_RE.findall(text)]
    candidates.append(text)
    for cand in candidates:
        cand = cand.strip()
        try:
            return json.loads(cand)
        except json.JSONDecodeError:
            pass
        for opener, closer in (("{", "}"), ("[", "]")):
            start, end = cand.find(opener), cand.rfind(closer)
            if start != -1 and end > start:
                try:
                    return json.loads(cand[start : end + 1])
                except json.JSONDecodeError:
                    continue
    return None


def check_syntax(code: str) -> str | None:
    """Renvoie ``None`` si ``code`` est syntaxiquement valide, sinon un message."""
    try:
        ast.parse(code)
        return None
    except SyntaxError as exc:
        return f"{exc.msg} (ligne {exc.lineno})"


def number_lines(source: str, start: int = 1) -> str:
    return "\n".join(f"{i:4d} | {line}" for i, line in enumerate(source.splitlines(), start))


def list_test_functions(code: str) -> list[str]:
    """Noms des fonctions/méthodes ``test_*`` d'un fichier de tests."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return []
    return [
        n.name
        for n in ast.walk(tree)
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test")
    ]


def prune_tests(code: str, names: set[str]) -> str:
    """Supprime les fonctions de test ``names`` (décorateurs inclus) en préservant le reste.

    Une classe de tests dont toutes les méthodes sont supprimées est supprimée à son tour
    (sinon le fichier serait syntaxiquement invalide).
    """
    tree = ast.parse(code)
    spans: list[tuple[int, int]] = []

    def span(node) -> tuple[int, int]:
        first = min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", [])])
        return first, node.end_lineno or node.lineno

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in names:
            spans.append(span(node))
        elif isinstance(node, ast.ClassDef):
            body = [b for b in node.body
                    if not (isinstance(b, ast.Expr) and isinstance(b.value, ast.Constant))]
            if body and all(isinstance(b, (ast.FunctionDef, ast.AsyncFunctionDef)) and b.name in names for b in body):
                spans.append(span(node))
    # on écarte les intervalles inclus dans un autre (méthodes d'une classe supprimée)
    spans = [s for s in spans if not any(o != s and o[0] <= s[0] and s[1] <= o[1] for o in spans)]
    lines = code.splitlines(keepends=True)
    for start, end in sorted(set(spans), reverse=True):
        del lines[start - 1 : end]
    return "".join(lines)


def function_ranges(source: str) -> list[tuple[str, int, int]]:
    """Liste ``(nom_qualifié, ligne_début, ligne_fin)`` des fonctions/méthodes du module."""
    out: list[tuple[str, int, int]] = []

    def walk(node: ast.AST, prefix: str) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                qn = f"{prefix}{child.name}"
                out.append((qn, child.lineno, child.end_lineno or child.lineno))
                walk(child, qn + ".")
            elif isinstance(child, ast.ClassDef):
                walk(child, f"{prefix}{child.name}.")
            else:
                walk(child, prefix)

    walk(ast.parse(source), "")
    return out


def function_of_line(source: str, line: int) -> str:
    """Nom qualifié de la fonction englobant ``line`` (la plus imbriquée) ou ``<module>``."""
    best = ("<module>", 0, 10**9)
    for name, start, end in function_ranges(source):
        if start <= line <= end and (end - start) < (best[2] - best[1]):
            best = (name, start, end)
    return best[0]


def truncate_text(text: str, limit: int = 3000) -> str:
    if len(text) <= limit:
        return text
    half = limit // 2
    return text[:half] + "\n[... tronqué ...]\n" + text[-half:]
