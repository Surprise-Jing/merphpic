import json
from pathlib import Path

from schemas.aesthetic import AestheticProfile
from schemas.prompt import Concept, PromptPackage
from tools.llm import call_llm


_PROMPT_PATH = Path(__file__).parent / "system_prompts" / "prompt.txt"


class PromptAgent:

    def __init__(self):
        self.system_prompt = _PROMPT_PATH.read_text(encoding="utf-8")

    def compose(self, concept: Concept, profile: AestheticProfile) -> PromptPackage:
        context = self._build_context(concept, profile)
        raw_response = call_llm(
            system_prompt=self.system_prompt,
            user_message=context,
        )
        data = _parse_json(raw_response)
        return PromptPackage(
            prompt=data["prompt"],
            negative_prompt=data["negative_prompt"],
            layout=data["layout"],
        )

    def _build_context(self, concept: Concept, profile: AestheticProfile) -> str:
        concept_dict = {
            "name": concept.name,
            "description": concept.description,
            "aesthetic_keywords": concept.aesthetic_keywords,
            "lighting_style": concept.lighting_style,
            "composition_style": concept.composition_style,
        }
        return "\n".join([
            "选定的美学概念：",
            json.dumps(concept_dict, ensure_ascii=False, indent=2),
            "\n谷子美学档案：",
            json.dumps(profile.to_dict(), ensure_ascii=False, indent=2),
        ])


def _parse_json(raw: str) -> dict:
    text = raw.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines)
    return json.loads(text)
