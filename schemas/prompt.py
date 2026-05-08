from dataclasses import dataclass


@dataclass
class Concept:
    name: str
    description: str
    aesthetic_keywords: list[str]
    lighting_style: str
    composition_style: str


@dataclass
class PromptPackage:
    prompt: str
    negative_prompt: str
    layout: str
