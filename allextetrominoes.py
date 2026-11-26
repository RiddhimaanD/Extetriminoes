# allextetrominoes.py: Extended tetromino-like shapes
# Copyright (C) 2024 Ramprasad S. Joshi
#
# This program is free software: you can redistribute it and/or modify it under
# the terms of the GNU General Public License as published by the Free Software
# Foundation, either version 3 of the License, or (at your option) any later
# version.

import numpy


# Each string is one row of a piece matrix (1 is occupied, 0 is empty).
# The first seven are the classic tetrominoes; the catalogue then includes the
# extended shapes printed in the assignment appendix.
_rows = [
    ["1111"],
    ["11", "11"],
    ["111", "100"],
    ["111", "010"],
    ["111", "001"],
    ["011", "110"],
    ["100", "011"],
    ["110", "101"],
    ["110", "101"],
    ["1111"],
    ["1111"],
    ["1110", "0001"],
    ["1101", "0010"],
    ["1100", "0011"],
    ["1011", "0100"],
    ["1010", "0101"],
    ["1001", "0110"],
    ["1000", "0111"],
    ["0110", "1001"],
    ["0100", "1011"],
    ["0010", "1101"],
    ["11", "10", "01"],
    ["10", "11", "01"],
    ["10", "01", "11"],
    ["110", "010", "001"],
    ["110", "001", "010"],
    ["110", "001", "001"],
    ["101", "010", "100"],
    ["101", "010", "010"],
    ["101", "010", "001"],
    ["100", "110", "001"],
    ["100", "101", "010"],
    ["100", "100", "011"],
    ["100", "011", "110"],
    ["100", "011", "010"],
    ["100", "011", "001"],
    ["100", "010", "101"],
    ["100", "010", "011"],
    ["010", "100", "110"],
    ["011", "100", "010"],
    ["011", "010", "100"],
    ["010", "110", "001"],
    ["010", "101", "100"],
    ["010", "101", "010"],
    ["010", "100", "011"],
    ["010", "010", "101"],
    ["010", "011", "100"],
    ["010", "010", "101"],
    ["010", "001", "110"],
    ["001", "110", "100"],
    ["001", "110", "010"],
    ["001", "110", "001"],
    ["001", "101", "010"],
    ["001", "011", "100"],
    ["001", "010", "110"],
    ["001", "010", "101"],
    ["001", "010", "110"],
    ["1100", "0010", "0001"],
    ["1000", "0110", "0001"],
    ["1000", "0101", "0010"],
    ["1000", "0100", "0011"],
    ["0100", "1010", "0001"],
    ["0100", "1001", "0010"],
    ["10", "10", "01", "01"],
    ["10", "10", "01", "01"],
    ["10", "01", "10", "01"],
    ["10", "01", "01", "01"],
    ["100", "100", "010", "001"],
    ["100", "010", "010", "001"],
    ["100", "010", "001", "010"],
    ["100", "010", "001", "100"],
    ["010", "100", "010", "001"],
    ["1000", "0100", "0100", "0001"],
    ["1000", "0100", "0010", "0001"],
]

for _index, _shape_rows in enumerate(_rows, start=1):
    globals()[f"Extetromino{_index}"] = numpy.array(
        [[cell == "1" for cell in row] for row in _shape_rows]
    )


def get_extetromino_at(index):
    """Gives a sequential extetromino, indexed starting at 1."""
    return eval("Extetromino" + str(index))


def get_any_extetromino(distribution=range(1, 74)):
    """Return a randomly selected piece according to a sequence of indices.

    Repeating an index in ``distribution`` increases that piece's probability.
    A range gives a uniform distribution over its indices.
    """
    return eval(
        "Extetromino"
        + str(distribution[numpy.random.randint(len(distribution))])
    )
