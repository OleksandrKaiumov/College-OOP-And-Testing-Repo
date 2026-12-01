"""Той самий виклик із перевіркою очікуваного значення."""

from app import Figure


def test_angles_with_assert():
    assert Figure("трикутник", 1).get_angles == 3
