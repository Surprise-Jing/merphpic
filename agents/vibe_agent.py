import json
from pathlib import Path

from schemas.aesthetic import AestheticProfile
from schemas.prompt import Concept
from tools.llm import call_llm


_PROMPT_PATH = Path(__file__).parent / "system_prompts" / "vibe.txt"


class VibeAgent:

    def __init__(self):
        self.system_prompt = _PROMPT_PATH.read_text(encoding="utf-8")

    def translate(self, profile: AestheticProfile, user_message: str = "") -> list[Concept]:
        context = self._build_context(profile, user_message)
        raw_response = call_llm(
            system_prompt=self.system_prompt,
            user_message=context,
        )
        data = _parse_json(raw_response)
        return [Concept(**c) for c in data["concepts"]]

    def _build_context(self, profile: AestheticProfile, user_message: str) -> str:
        parts = [
            "谷子美学档案：",
            json.dumps(profile.to_dict(), ensure_ascii=False, indent=2),
        ]
        if user_message:
            parts.append(f"\n用户意图：{user_message}")
        else:
            parts.append("\n用户意图：（未提供，请根据角色气质自由发挥）")
        return "\n".join(parts)


def _parse_json(raw: str) -> dict:
    text = raw.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines)
    return json.loads(text)
