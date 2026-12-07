import unittest
from models import Opening, Room, Wallpaper, PackMaterial, Linoleum, Paint, Project


class TestMaterialCalculations(unittest.TestCase):
    def setUp(self):
        # Тестова кімната: 5 м × 4 м, висота 2.7 м
        # Периметр = 2 * (5 + 4) = 18 м
        # Загальна площа стін = 18 * 2.7 = 48.6 м²
        # Прорізи: двері (0.9 * 2.1 = 1.89 м²) та вікно (1.5 * 1.4 = 2.10 м²). Разом = 3.99 м²
        # Чиста площа стін = 48.6 - 3.99 = 44.61 м²
        # Площа підлоги/стелі = 5 * 4 = 20.0 м²
        self.room = Room(
            name="Спальня",
            length=5.0,
            width=4.0,
            height=2.7,
            openings=[Opening(0.9, 2.1, "Двері"), Opening(1.5, 1.4, "Вікно")]
        )

    def test_room_areas(self):
        self.assertAlmostEqual(self.room.wall_area, 44.61, places=2)
        self.assertAlmostEqual(self.room.floor_area, 20.0, places=2)

    def test_laminate_calculation(self):
        # 20 м² * 1.10 (запас 10%) = 22 м². 22 / 2.13 = 10.33 -> 11 упаковок
        laminate = PackMaterial("Ламінат", pack_area=2.13, waste=0.10)
        self.assertEqual(laminate.calculate(self.room), 11)

    def test_wallpaper_calculation(self):
        # Периметр 18 м / 1.06 м = 17 смуг. З рулону 10.05 м при висоті 2.7 м виходить 3 смуги.
        # (17 / 3) * 1.08 (запас 8%) = 6.12 -> 7 рулонів
        wallpaper = Wallpaper("Шпалери", roll_width=1.06, roll_length=10.05, rapport=0.0, waste=0.08)
        self.assertEqual(wallpaper.calculate(self.room), 7)

    def test_linoleum_calculation(self):
        # Ширина кімнати 4 м / ширина рулону 3 м = 2 смуги по 5 м = 10 м.
        # 10 * 1.08 (запас 8%) = 10.8 -> 11 пог. м
        linoleum = Linoleum("Лінолеум", roll_width=3.0, waste=0.08)
        self.assertEqual(linoleum.calculate(self.room), 11)

    def test_paint_calculation(self):
        # Чиста S стін 44.61 м² * 1.10 (запас) * 2 шари * 0.12 л/м² = 11.77 -> 12 л
        paint = Paint("Фарба", consumption=0.12, layers=2, waste=0.10, surface="wall")
        self.assertEqual(paint.calculate(self.room), 12)

    def test_project_summary(self):
        project = Project()
        project.add_room(self.room)
        lam = PackMaterial("Ламінат", pack_area=2.13, waste=0.10)
        project.add_calculation(self.room, lam)
        project.add_calculation(self.room, lam)
        self.assertEqual(project.get_summary()[("Ламінат", "уп.")], 22)


if __name__ == "__main__":
    unittest.main()