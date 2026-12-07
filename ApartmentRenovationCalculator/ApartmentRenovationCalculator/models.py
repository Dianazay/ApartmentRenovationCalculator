from abc import ABC, abstractmethod
from dataclasses import dataclass, field
import math


@dataclass
class Opening:
    """Клас для опису прорізу (вікна або дверей)."""
    width: float
    height: float
    name: str = "Проріз"

    @property
    def area(self) -> float:
        return self.width * self.height


@dataclass
class Room:
    """Клас для опису приміщення та обчислення площ його поверхонь."""
    name: str
    length: float
    width: float
    height: float
    openings: list[Opening] = field(default_factory=list)

    @property
    def perimeter(self) -> float:
        return 2 * (self.length + self.width)

    @property
    def wall_area(self) -> float:
        holes = sum(o.area for o in self.openings)
        return max(0.0, self.perimeter * self.height - holes)

    @property
    def floor_area(self) -> float:
        return self.length * self.width

    @property
    def ceiling_area(self) -> float:
        return self.length * self.width


class Material(ABC):
    """Абстрактний базовий клас для будівельних та оздоблювальних матеріалів."""
    def __init__(self, name: str, waste: float, unit: str):
        self.name = name
        self.waste = waste  # Коефіцієнт запасу k (наприклад, 0.10 для 10%)
        self.unit = unit

    @abstractmethod
    def calculate(self, room: Room) -> int:
        """Обчислює необхідну кількість матеріалу в одиницях продажу."""
        pass


class Wallpaper(Material):
    """Розрахунок шпалер методом вертикальних смуг з урахуванням рапорту."""
    def __init__(self, name: str, roll_width: float, roll_length: float,
                 rapport: float, waste: float):
        super().__init__(name, waste, "рул.")
        self.roll_width = roll_width
        self.roll_length = roll_length
        self.rapport = rapport

    def calculate(self, room: Room) -> int:
        # Кількість вертикальних смуг для периметра приміщення
        strips_needed = math.ceil(room.perimeter / self.roll_width)
        # Довжина однієї смуги з урахуванням висоти стелі та рапорту малюнка
        strip_length = room.height + self.rapport
        strips_per_roll = math.floor(self.roll_length / strip_length)

        if strips_per_roll <= 0:
            raise ValueError("Висота стелі разом із рапортом перевищує довжину рулону.")

        raw_rolls = strips_needed / strips_per_roll
        return math.ceil(raw_rolls * (1 + self.waste))


class PackMaterial(Material):
    """Розрахунок штучних матеріалів в упаковках (ламінат, кварцвініл, плитка)."""
    def __init__(self, name: str, pack_area: float, waste: float, surface: str = "floor"):
        super().__init__(name, waste, "уп.")
        self.pack_area = pack_area
        self.surface = surface  # "floor" (підлога) або "wall" (стіни)

    def calculate(self, room: Room) -> int:
        base_area = room.wall_area if self.surface == "wall" else room.floor_area
        calc_area = base_area * (1 + self.waste)
        return math.ceil(calc_area / self.pack_area)


class Linoleum(Material):
    """Розрахунок лінолеуму в погонних метрах з урахуванням ширини рулону."""
    def __init__(self, name: str, roll_width: float, waste: float):
        super().__init__(name, waste, "пог. м")
        self.roll_width = roll_width

    def calculate(self, room: Room) -> int:
        strips = math.ceil(room.width / self.roll_width)
        linear_meters = strips * room.length * (1 + self.waste)
        return math.ceil(linear_meters)


class Paint(Material):
    """Розрахунок фарби в літрах з урахуванням кількості шарів та норми витрати."""
    def __init__(self, name: str, consumption: float, layers: int,
                 waste: float, surface: str = "wall"):
        super().__init__(name, waste, "л")
        self.consumption = consumption  # Норма витрати (л/м²)
        self.layers = layers            # Кількість шарів
        self.surface = surface          # "wall" або "ceiling"

    def calculate(self, room: Room) -> int:
        base_area = room.wall_area if self.surface == "wall" else room.ceiling_area
        calc_area = base_area * (1 + self.waste)
        liters = calc_area * self.layers * self.consumption
        return math.ceil(liters)


@dataclass
class CalculationRecord:
    """Запис про розрахунок конкретного матеріалу для конкретної кімнати."""
    room: Room
    material: Material
    quantity: int


class Project:
    """Клас проєкту ремонту: зберігає приміщення та формує підсумковий розрахунок."""
    def __init__(self):
        self.rooms: list[Room] = []
        self.records: list[CalculationRecord] = []

    def add_room(self, room: Room) -> None:
        self.rooms.append(room)

    def add_calculation(self, room: Room, material: Material) -> CalculationRecord:
        qty = material.calculate(room)
        record = CalculationRecord(room=room, material=material, quantity=qty)
        self.records.append(record)
        return record

    def get_summary(self) -> dict[tuple[str, str], int]:
        """Агрегує однакові матеріали по всіх приміщеннях квартири."""
        summary: dict[tuple[str, str], int] = {}
        for rec in self.records:
            key = (rec.material.name, rec.material.unit)
            summary[key] = summary.get(key, 0) + rec.quantity
        return summary