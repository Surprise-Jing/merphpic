import json
import os
from pathlib import Path

from agents.vision_agent import VisionAgent
from agents.vibe_agent import VibeAgent
from agents.prompt_agent import PromptAgent
from agents.generate_agent import GenerateAgent


def run_pipeline(
    image_path: str,
    user_message: str = "",
    concept_index: int = 0,
    output_dir: str = "outputs",
) -> dict:
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    vision_agent = VisionAgent()
    profile = vision_agent.analyze(image_path)
    _save_artifact(output_dir, "01_aesthetic_profile.json", profile.to_dict())

    vibe_agent = VibeAgent()
    concepts = vibe_agent.translate(profile, user_message)
    concepts_data = [
        {
            "name": c.name,
            "description": c.description,
            "aesthetic_keywords": c.aesthetic_keywords,
            "lighting_style": c.lighting_style,
            "composition_style": c.composition_style,
        }
        for c in concepts
    ]
    _save_artifact(output_dir, "02_concepts.json", {"concepts": concepts_data})

    selected = concepts[concept_index]
    prompt_agent = PromptAgent()
    prompt_package = prompt_agent.compose(selected, profile)
    pkg_data = {
        "prompt": prompt_package.prompt,
        "negative_prompt": prompt_package.negative_prompt,
        "layout": prompt_package.layout,
    }
    _save_artifact(output_dir, "03_prompt_package.json", pkg_data)

    generate_agent = GenerateAgent(output_dir=output_dir)
    result_path = generate_agent.generate(
        image_path=image_path,
        prompt=prompt_package.prompt,
        negative_prompt=prompt_package.negative_prompt,
    )

    return {
        "image_path": result_path,
        "aesthetic_profile": profile.to_dict(),
        "concepts": concepts_data,
        "selected_concept": concepts_data[concept_index],
        "prompt_package": pkg_data,
    }


def _save_artifact(output_dir: str, filename: str, data: dict) -> None:
    filepath = os.path.join(output_dir, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
