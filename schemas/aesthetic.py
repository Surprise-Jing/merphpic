from dataclasses import dataclass, field


@dataclass
class AestheticProfile:
    character: str
    product_type: str
    color_palette: str
    mood: str
    visual_features: list[str] = field(default_factory=list)
    suggested_scene: str = ""

    def to_dict(self) -> dict:
        return {
            "character": self.character,
            "product_type": self.product_type,
            "color_palette": self.color_palette,
            "mood": self.mood,
            "visual_features": self.visual_features,
            "suggested_scene": self.suggested_scene,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "AestheticProfile":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})
