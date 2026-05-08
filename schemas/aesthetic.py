from dataclasses import dataclass, field


@dataclass
class CharacterCandidate:
    name: str
    confidence: float

    def to_dict(self) -> dict:
        return {"name": self.name, "confidence": self.confidence}

    @classmethod
    def from_dict(cls, data: dict) -> "CharacterCandidate":
        return cls(name=data["name"], confidence=float(data["confidence"]))


@dataclass
class AestheticProfile:
    possible_characters: list[CharacterCandidate]
    visual_clues: list[str]
    merch_type_guess: str
    color_palette: str
    mood: str
    confirmed_character: str = ""

    def to_dict(self) -> dict:
        return {
            "possible_characters": [c.to_dict() for c in self.possible_characters],
            "visual_clues": self.visual_clues,
            "merch_type_guess": self.merch_type_guess,
            "color_palette": self.color_palette,
            "mood": self.mood,
            "confirmed_character": self.confirmed_character,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "AestheticProfile":
        chars = [
            CharacterCandidate.from_dict(c)
            for c in data.get("possible_characters", [])
        ]
        return cls(
            possible_characters=chars,
            visual_clues=data.get("visual_clues", []),
            merch_type_guess=data.get("merch_type_guess", ""),
            color_palette=data.get("color_palette", ""),
            mood=data.get("mood", ""),
            confirmed_character=data.get("confirmed_character", ""),
        )
