"""Compte bancaire simplifié (module cible n°2, orienté objet et états)."""

from __future__ import annotations


class InsufficientFundsError(Exception):
    """Levée lorsqu'un retrait dépasse le solde + découvert autorisé."""


class BankAccount:
    """Compte bancaire avec historique et découvert autorisé optionnel.

    Attributs publics : ``owner``, ``balance``, ``overdraft_limit``, ``history``
    (liste de couples ``(type_operation, montant)``).
    """

    def __init__(self, owner: str, balance: float = 0.0, overdraft_limit: float = 0.0):
        """Crée un compte.

        ``owner`` ne doit pas être vide (``ValueError``) ; ``overdraft_limit``
        doit être positif ou nul (``ValueError``).
        """
        if not owner:
            raise ValueError("owner is required")
        if overdraft_limit < 0:
            raise ValueError("overdraft_limit must be >= 0")
        self.owner = owner
        self.balance = balance
        self.overdraft_limit = overdraft_limit
        self.history: list[tuple[str, float]] = []

    def deposit(self, amount: float) -> float:
        """Dépose ``amount`` (strictement positif, sinon ``ValueError``).

        Renvoie le nouveau solde et ajoute ``("deposit", amount)`` à l'historique.
        """
        if amount <= 0:
            raise ValueError("amount must be positive")
        self.balance += amount
        self.history.append(("deposit", amount))
        return self.balance

    def withdraw(self, amount: float) -> float:
        """Retire ``amount`` (strictement positif, sinon ``ValueError``).

        Le solde peut descendre jusqu'à ``-overdraft_limit`` inclus ; au-delà,
        ``InsufficientFundsError`` est levée et rien n'est modifié. Renvoie le
        nouveau solde et ajoute ``("withdraw", amount)`` à l'historique.
        """
        if amount <= 0:
            raise ValueError("amount must be positive")
        if self.balance - amount < -self.overdraft_limit:
            raise InsufficientFundsError("insufficient funds")
        self.balance -= amount
        self.history.append(("withdraw", amount))
        return self.balance

    def transfer(self, other: "BankAccount", amount: float) -> None:
        """Transfère ``amount`` vers le compte ``other``.

        Lève ``ValueError`` si ``other`` est le même compte, et les mêmes
        erreurs que :meth:`withdraw` / :meth:`deposit` sinon.
        """
        if other is self:
            raise ValueError("cannot transfer to the same account")
        self.withdraw(amount)
        other.deposit(amount)

    def apply_interest(self, rate: float) -> float:
        """Applique des intérêts au taux ``rate`` (entre 0 et 1 inclus).

        Les intérêts ne s'appliquent qu'à un solde strictement positif ; un
        solde nul ou négatif n'est pas modifié. Renvoie le montant des intérêts
        ajoutés (0 si aucun). ``rate`` hors de [0, 1] lève ``ValueError``.
        """
        if rate < 0 or rate > 1:
            raise ValueError("rate must be between 0 and 1")
        if self.balance <= 0:
            return 0.0
        interest = round(self.balance * rate, 2)
        self.balance += interest
        self.history.append(("interest", interest))
        return interest

    def statement(self, last: int = 5) -> list[str]:
        """Renvoie les ``last`` dernières opérations sous forme ``"type: montant"``.

        ``last`` doit être strictement positif (``ValueError`` sinon). Les
        opérations sont dans l'ordre chronologique.
        """
        if last < 1:
            raise ValueError("last must be >= 1")
        return [f"{kind}: {amount:.2f}" for kind, amount in self.history[-last:]]
