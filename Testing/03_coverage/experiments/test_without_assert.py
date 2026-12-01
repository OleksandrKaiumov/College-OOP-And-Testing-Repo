"""Навмисно слабкий тест для досліду з обмеженнями coverage."""

from app import Figure


def test_angles_without_assert():
    Figure("трикутник", 1).get_angles
