"""Strategies for selecting the next shape from a catalog."""

from abc import ABC, abstractmethod
from math import isfinite
from numbers import Real
import random
from typing import Dict, Mapping, Optional

from game_shape import Shape
from game_shape_catalog import ShapeCatalog


class PieceSelectionStrategy(ABC):
    """Policy that returns the next fresh piece available in a catalog."""

    @abstractmethod
    def next_piece(self, catalog: ShapeCatalog) -> Shape:
        """Choose and create the next shape from ``catalog``."""


class WeightedRandomSelectionStrategy(PieceSelectionStrategy):
    """Choose catalog entries independently according to relative weights.

    Weights need not sum to one. A weight of zero disables that entry; names
    omitted from the mapping are also excluded. Draws are with replacement,
    so consecutive duplicates are possible. Pass ``seed`` to make a sequence
    reproducible.
    """

    def __init__(self, weights: Mapping[str, Real], seed: Optional[int] = None):
        if not isinstance(weights, Mapping) or not weights:
            raise ValueError("Weights must be a non-empty mapping of names to numbers")

        self._weights: Dict[str, float] = {}
        for name, weight in weights.items():
            if not isinstance(name, str) or not name.strip():
                raise ValueError("Every weighted shape name must be a non-empty string")
            if isinstance(weight, bool) or not isinstance(weight, Real):
                raise TypeError(f"Weight for {name!r} must be a real number")
            numeric_weight = float(weight)
            if not isfinite(numeric_weight) or numeric_weight < 0:
                raise ValueError(f"Weight for {name!r} must be finite and non-negative")
            self._weights[name] = numeric_weight

        if not any(weight > 0 for weight in self._weights.values()):
            raise ValueError("At least one shape must have a positive weight")
        if not isfinite(sum(self._weights.values())):
            raise ValueError("The sum of shape weights must be finite")
        self._random = random.Random(seed)

    @property
    def weights(self) -> Dict[str, float]:
        """Return a copy of the configured relative weights."""
        return self._weights.copy()

    @property
    def probabilities(self) -> Dict[str, float]:
        """Return normalized probabilities, including zero-weight entries."""
        total = sum(self._weights.values())
        return {name: weight / total for name, weight in self._weights.items()}

    def next_piece(self, catalog: ShapeCatalog) -> Shape:
        """Select a weighted name and ask the catalog for a fresh shape."""
        catalog_names = set(catalog.names())
        unknown = set(self._weights) - catalog_names
        if unknown:
            names = ", ".join(sorted(unknown))
            raise ValueError(f"Weighted shapes are missing from the catalog: {names}")

        names = [name for name, weight in self._weights.items() if weight > 0]
        weights = [self._weights[name] for name in names]
        selected_name = self._random.choices(names, weights=weights, k=1)[0]
        return catalog.create(selected_name)

