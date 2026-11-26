"""Named shape definitions for the UI-independent ExTetris core."""

from typing import Callable, Dict, Iterable, Tuple

from game_shape import PolyominoShape, Shape


ShapeFactory = Callable[[], Shape]


class ShapeCatalog:
    """Store named shape factories and create fresh shape instances.

    A catalog defines what pieces exist. It does not decide which piece is
    selected next; selection and probability belong to a separate policy.
    """

    def __init__(self, definitions: Iterable[Tuple[str, ShapeFactory]] = ()):
        self._definitions: Dict[str, ShapeFactory] = {}
        for name, factory in definitions:
            self.register(name, factory)

    def register(self, name: str, factory: ShapeFactory) -> None:
        """Add a named factory, rejecting invalid or duplicate entries."""
        if not isinstance(name, str) or not name.strip():
            raise ValueError("A shape name must be a non-empty string")
        if name in self._definitions:
            raise ValueError(f"A shape named {name!r} is already registered")
        if not callable(factory):
            raise TypeError("A shape factory must be callable")
        self._definitions[name] = factory

    def names(self) -> Tuple[str, ...]:
        """Return registered names in registration order."""
        return tuple(self._definitions)

    @classmethod
    def from_legacy_extetrominoes(cls, indices=range(1, 74)):
        """Build a coordinate-based catalog from the starter piece matrices.

        This bridge keeps the new engine usable while the starter catalogue is
        being replaced with maintained coordinate definitions.
        """
        from allextetrominoes import get_extetromino_at

        catalog = cls()
        for index in indices:
            matrix = get_extetromino_at(index)
            cells = tuple(
                (row, column)
                for row, values in enumerate(matrix)
                for column, occupied in enumerate(values)
                if occupied
            )
            catalog.register(
                f"extetromino_{index}",
                lambda cells=cells: PolyominoShape(cells),
            )
        return catalog

    def create(self, name: str) -> Shape:
        """Create a fresh shape by name and verify the factory result."""
        try:
            factory = self._definitions[name]
        except KeyError:
            raise KeyError(f"Unknown shape {name!r}") from None
        shape = factory()
        if not isinstance(shape, Shape):
            raise TypeError(f"Factory for {name!r} did not return a Shape")
        return shape
