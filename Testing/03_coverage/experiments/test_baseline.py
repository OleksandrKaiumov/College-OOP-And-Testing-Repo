"""Початковий набір: перевірено лише трикутник."""

from app import Figure


def test_triangle_only():
    assert Figure("трикутник", 1).get_angles == 3
