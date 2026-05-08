import json
import os
from pathlib import Path

from agents.vision_agent import VisionAgent
from agents.vibe_agent import VibeAgent
from agents.prompt_agent import PromptAgent
from agents.generate_agent import GenerateAgent
from schemas.aesthetic import AestheticProfile


def analyze_image(image_path: str, output_dir: str = "outputs") -> AestheticProfile:
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    vision_agent = VisionAgent()
    profile = vision_agent.analyze(image_path)
    _save_artifact(output_dir, "01_aesthetic_profile.json", profile.to_dict())
    return profile


def confirm_character(
    profile: AestheticProfile, confirmed_character: str | None
) -> AestheticProfile:
    if confirmed_character is not None:
        profile.confirmed_character = confirmed_character
    else:
        if profile.possible_characters:
            best = max(profile.possible_characters, key=lambda c: c.confidence)
            if "unknown" not in best.name.lower() and "未知" not in best.name:
                profile.confirmed_character = best.name
            else:
                profile.confirmed_character = ""
        else:
            profile.confirmed_character = ""
    return profile


def generate_from_profile(
    profile: AestheticProfile,
    image_path: str,
    user_message: str = "",
    concept_index: int = 0,
    output_dir: str = "outputs",
) -> dict:
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    vibe_agent = VibeAgent()
    concepts = vibe_agent.translate(profile, user_message)
    concepts_data = [
        {
            "name": c.name,
            "description": c.description,
            "aesthetic_keywords": c.aesthetic_keywords,
            "lighting_style": c.lighting_style,
            "composition_rules": c.composition_rules.to_dict(),
            "background_complexity": c.background_complexity,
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


def run_pipeline(
    image_path: str,
    user_message: str = "",
    concept_index: int = 0,
    output_dir: str = "outputs",
    confirmed_character: str | None = None,
) -> dict:
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    profile = analyze_image(image_path, output_dir)
    profile = confirm_character(profile, confirmed_character)
    return generate_from_profile(
        profile, image_path, user_message, concept_index, output_dir
    )


def _save_artifact(output_dir: str, filename: str, data: dict) -> None:
    filepath = os.path.join(output_dir, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
