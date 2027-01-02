from dataclasses import dataclass

DIPLOMA_LEVEL_LABELS: dict[int, str] = {
    1: "Niveau 1 Maîtrise des savoirs de base",
    2: "Niveau 2 Effectuer des activités simples",
    3: "Niveau 3 Diplômes équivalents au CAP/BEP",
    4: "Niveau 4 Baccalauréat",
    5: "Niveau 5 Diplômes de niveau bac +2",
    6: "Niveau 6 Licence/diplômes équivalents",
    7: "Niveau 7 Master/diplômes équivalents",
    8: "Niveau 8 Doctorat/diplômes équivalents",
}


@dataclass(frozen=True)
class Diploma:
    MAX_DIPLOMA_LEVEL = 8
    MIN_DIPLOMA_LEVEL = 1

    value: int  # 1-8=CNCP levels

    def __new__(cls, value: int):
        if not isinstance(value, int):
            raise ValueError("Diploma level must be an integer")
        if value < cls.MIN_DIPLOMA_LEVEL or value > cls.MAX_DIPLOMA_LEVEL:
            raise ValueError("Diploma level must be between 1 and 8")

        return super().__new__(cls)

    def __str__(self) -> str:
        return str(self.value)
