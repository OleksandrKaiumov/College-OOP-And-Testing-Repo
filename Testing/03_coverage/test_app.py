import pytest

from app import Figure


@pytest.mark.parametrize(
    ("figure_type", "expected_angles"),
    [("квадрат", 4), ("прямокутник", 4), ("трикутник", 3)],
    ids=["square", "rectangle", "triangle"],
)
def test_get_angles(figure_type, expected_angles):
    assert Figure(figure_type, 1).get_angles == expected_angles


@pytest.mark.parametrize("length", [1, 5, 100])
def test_saved_attributes(length):
    figure = Figure("квадрат", length)
    assert figure.type == "квадрат"
    assert figure.length == length


@pytest.mark.parametrize("length", [0, -1])
def test_invalid_length(length):
    with pytest.raises(AssertionError, match="Довжина має бути більшою за 0!"):
        Figure("квадрат", length)


@pytest.mark.parametrize("figure_type", ["коло", ""])
def test_invalid_type(figure_type):
    with pytest.raises(AssertionError, match="Невідомий тип фігури"):
        Figure(figure_type, 1)


def test_unknown_type_uses_fallback():
    figure = Figure("квадрат", 1)
    figure.type = "коло"
    assert figure.get_angles == 0
