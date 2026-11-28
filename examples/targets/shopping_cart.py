"""Panier d'achat avec remises et frais de port (module cible n°3)."""

from __future__ import annotations

from dataclasses import dataclass

SHIPPING_FEE = 5.99
FREE_SHIPPING_THRESHOLD = 50.0
COUPONS = {"SAVE10": 0.10, "SAVE20": 0.20}


@dataclass
class Item:
    """Ligne de panier."""

    name: str
    unit_price: float
    quantity: int = 1

    @property
    def subtotal(self) -> float:
        return round(self.unit_price * self.quantity, 2)


class ShoppingCart:
    """Panier : ajout/retrait d'articles, coupon, total TTC simplifié."""

    def __init__(self) -> None:
        self.items: dict[str, Item] = {}
        self.coupon: str | None = None

    def add(self, name: str, unit_price: float, quantity: int = 1) -> None:
        """Ajoute ``quantity`` unités de ``name``.

        ``unit_price`` doit être >= 0 et ``quantity`` >= 1 (``ValueError``
        sinon). Si l'article existe déjà, les quantités sont cumulées (le prix
        initial est conservé).
        """
        if unit_price < 0:
            raise ValueError("unit_price must be >= 0")
        if quantity < 1:
            raise ValueError("quantity must be >= 1")
        if name in self.items:
            self.items[name].quantity += quantity
        else:
            self.items[name] = Item(name, unit_price, quantity)

    def remove(self, name: str, quantity: int | None = None) -> None:
        """Retire ``quantity`` unités de ``name`` (tout l'article si ``None``).

        ``KeyError`` si l'article est absent. Si ``quantity`` est supérieure ou
        égale à la quantité présente, l'article est supprimé. ``quantity`` < 1
        lève ``ValueError``.
        """
        if name not in self.items:
            raise KeyError(name)
        if quantity is None:
            del self.items[name]
            return
        if quantity < 1:
            raise ValueError("quantity must be >= 1")
        item = self.items[name]
        if quantity >= item.quantity:
            del self.items[name]
        else:
            item.quantity -= quantity

    def apply_coupon(self, code: str) -> None:
        """Enregistre un coupon (``SAVE10`` = -10 %, ``SAVE20`` = -20 %).

        La casse est ignorée. Un code inconnu lève ``ValueError``.
        """
        normalized = code.strip().upper()
        if normalized not in COUPONS:
            raise ValueError(f"unknown coupon: {code}")
        self.coupon = normalized

    def subtotal(self) -> float:
        """Somme des sous-totaux des lignes, arrondie à 2 décimales."""
        return round(sum(item.subtotal for item in self.items.values()), 2)

    def discount(self) -> float:
        """Remise totale, arrondie à 2 décimales.

        - remise quantité : 5 % si sous-total >= 100, 10 % si >= 200 (non cumulée) ;
        - remise coupon : appliquée sur le sous-total après remise quantité.
        """
        subtotal = self.subtotal()
        if subtotal >= 200:
            volume_rate = 0.10
        elif subtotal >= 100:
            volume_rate = 0.05
        else:
            volume_rate = 0.0
        volume_discount = subtotal * volume_rate
        coupon_discount = 0.0
        if self.coupon is not None:
            coupon_discount = (subtotal - volume_discount) * COUPONS[self.coupon]
        return round(volume_discount + coupon_discount, 2)

    def shipping(self) -> float:
        """Frais de port : 0 si panier vide ou sous-total (après remises) >= 50."""
        if not self.items:
            return 0.0
        if self.subtotal() - self.discount() >= FREE_SHIPPING_THRESHOLD:
            return 0.0
        return SHIPPING_FEE

    def total(self) -> float:
        """Total à payer = sous-total - remises + frais de port (2 décimales)."""
        return round(self.subtotal() - self.discount() + self.shipping(), 2)
