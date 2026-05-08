from dataclasses import dataclass


@dataclass
class CompositionRules:
    subject_priority: str = "HIGH"
    background_priority: str = "LOW"
    centered: bool = True
    occlusion_allowed: bool = False

    def to_dict(self) -> dict:
        return {
            "subject_priority": self.subject_priority,
            "background_priority": self.background_priority,
            "centered": self.centered,
            "occlusion_allowed": self.occlusion_allowed,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "CompositionRules":
        return cls(
            subject_priority=data.get("subject_priority", "HIGH"),
            background_priority=data.get("background_priority", "LOW"),
            centered=data.get("centered", True),
            occlusion_allowed=data.get("occlusion_allowed", False),
        )


@dataclass
class Concept:
    name: str
    description: str
    aesthetic_keywords: list[str]
    lighting_style: str
    composition_rules: CompositionRules
    background_complexity: str


@dataclass
class PromptPackage:
    prompt: str
    negative_prompt: str
    layout: str
