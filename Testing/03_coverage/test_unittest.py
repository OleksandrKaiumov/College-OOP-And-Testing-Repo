import unittest

from app import Figure


class TestFigure(unittest.TestCase):
    def test_square_has_four_angles(self):
        self.assertEqual(Figure("квадрат", 1).get_angles, 4)

    def test_rectangle_has_four_angles(self):
        self.assertEqual(Figure("прямокутник", 1).get_angles, 4)

    def test_triangle_has_three_angles(self):
        self.assertEqual(Figure("трикутник", 1).get_angles, 3)

    def test_saved_attributes(self):
        for length in [1, 5, 100]:
            with self.subTest(length=length):
                figure = Figure("квадрат", length)
                self.assertEqual(figure.type, "квадрат")
                self.assertEqual(figure.length, length)

    def test_invalid_length(self):
        for length in [0, -1]:
            with self.subTest(length=length):
                with self.assertRaisesRegex(
                    AssertionError, "Довжина має бути більшою за 0!"
                ):
                    Figure("квадрат", length)

    def test_invalid_type(self):
        for figure_type in ["коло", ""]:
            with self.subTest(figure_type=figure_type):
                with self.assertRaisesRegex(AssertionError, "Невідомий тип фігури"):
                    Figure(figure_type, 1)

    def test_unknown_type_uses_fallback(self):
        figure = Figure("квадрат", 1)
        figure.type = "коло"
        self.assertEqual(figure.get_angles, 0)


if __name__ == "__main__":
    unittest.main()
