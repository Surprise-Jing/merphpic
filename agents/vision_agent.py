import json
from pathlib import Path

from schemas.aesthetic import AestheticProfile
from tools.llm import call_vision_llm
from tools.image_tools import load_image_as_base64


_PROMPT_PATH = Path(__file__).parent / "system_prompts" / "vision.txt"


class VisionAgent:

    def __init__(self):
        self.system_prompt = _PROMPT_PATH.read_text(encoding="utf-8")

    def analyze(self, image_path: str) -> AestheticProfile:
        image_base64 = load_image_as_base64(image_path)
        raw_response = call_vision_llm(
            system_prompt=self.system_prompt,
            image_base64=image_base64,
            user_message="请分析这张谷子照片，输出美学档案。",
        )
        data = _parse_json(raw_response)
        return AestheticProfile.from_dict(data)


def _parse_json(raw: str) -> dict:
    text = raw.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines)
    return json.loads(text)
