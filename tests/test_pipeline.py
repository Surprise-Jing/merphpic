import os
import tempfile
from unittest.mock import patch

from schemas.aesthetic import AestheticProfile, CharacterCandidate
from schemas.prompt import Concept, CompositionRules, PromptPackage


MOCK_PROFILE = AestheticProfile(
    possible_characters=[
        CharacterCandidate("角色A", 0.8),
        CharacterCandidate("角色B", 0.15),
    ],
    visual_clues=["特征1"],
    merch_type_guess="立牌",
    color_palette="蓝、白",
    mood="清新",
    confirmed_character="角色A",
)

MOCK_CONCEPTS = [
    Concept(
        "柔光简约", "简洁柔光背景", ["柔光", "简约"], "均匀光",
        CompositionRules(), "MINIMAL",
    ),
    Concept(
        "质感沉稳", "深色质感背景", ["质感", "沉稳"], "侧光",
        CompositionRules(), "LOW",
    ),
    Concept(
        "暖调散景", "暖色散景背景", ["暖调", "散景"], "暖光",
        CompositionRules(), "LOW",
    ),
]

MOCK_PROMPT_PKG = PromptPackage(
    prompt="将背景替换为柔和渐变",
    negative_prompt="cluttered background, occluded subject",
    layout="居中构图",
)


@patch("workflows.pipeline.GenerateAgent")
@patch("workflows.pipeline.PromptAgent")
@patch("workflows.pipeline.VibeAgent")
@patch("workflows.pipeline.VisionAgent")
def test_run_pipeline(MockVision, MockVibe, MockPrompt, MockGenerate):
    MockVision.return_value.analyze.return_value = MOCK_PROFILE
    MockVibe.return_value.translate.return_value = MOCK_CONCEPTS
    MockPrompt.return_value.compose.return_value = MOCK_PROMPT_PKG
    MockGenerate.return_value.generate.return_value = "/tmp/result.png"

    from workflows.pipeline import run_pipeline

    with tempfile.TemporaryDirectory() as tmpdir:
        result = run_pipeline(
            "/fake/input.png", "好看的",
            output_dir=tmpdir, confirmed_character="角色A",
        )

        assert result["image_path"] == "/tmp/result.png"
        assert len(result["aesthetic_profile"]["possible_characters"]) == 2
        assert result["aesthetic_profile"]["merch_type_guess"] == "立牌"
        assert len(result["concepts"]) == 3
        assert result["selected_concept"]["name"] == "柔光简约"
        assert "composition_rules" in result["selected_concept"]
        assert os.path.exists(os.path.join(tmpdir, "01_aesthetic_profile.json"))
        assert os.path.exists(os.path.join(tmpdir, "02_concepts.json"))
        assert os.path.exists(os.path.join(tmpdir, "03_prompt_package.json"))


@patch("workflows.pipeline.GenerateAgent")
@patch("workflows.pipeline.PromptAgent")
@patch("workflows.pipeline.VibeAgent")
@patch("workflows.pipeline.VisionAgent")
def test_run_pipeline_selects_concept(MockVision, MockVibe, MockPrompt, MockGenerate):
    MockVision.return_value.analyze.return_value = MOCK_PROFILE
    MockVibe.return_value.translate.return_value = MOCK_CONCEPTS
    MockPrompt.return_value.compose.return_value = MOCK_PROMPT_PKG
    MockGenerate.return_value.generate.return_value = "/tmp/result.png"

    from workflows.pipeline import run_pipeline

    with tempfile.TemporaryDirectory() as tmpdir:
        result = run_pipeline(
            "/fake/input.png", concept_index=2,
            output_dir=tmpdir, confirmed_character="角色A",
        )
        assert result["selected_concept"]["name"] == "暖调散景"


@patch("workflows.pipeline.VisionAgent")
def test_analyze_image(MockVision):
    MockVision.return_value.analyze.return_value = MOCK_PROFILE

    from workflows.pipeline import analyze_image

    with tempfile.TemporaryDirectory() as tmpdir:
        profile = analyze_image("/fake/input.png", output_dir=tmpdir)
        assert len(profile.possible_characters) == 2
        assert os.path.exists(os.path.join(tmpdir, "01_aesthetic_profile.json"))


def test_confirm_character_auto_select():
    from workflows.pipeline import confirm_character

    profile = AestheticProfile(
        possible_characters=[
            CharacterCandidate("角色A", 0.8),
            CharacterCandidate("角色B", 0.15),
        ],
        visual_clues=[], merch_type_guess="", color_palette="", mood="",
    )
    result = confirm_character(profile, None)
    assert result.confirmed_character == "角色A"


def test_confirm_character_skip():
    from workflows.pipeline import confirm_character

    profile = AestheticProfile(
        possible_characters=[
            CharacterCandidate("角色A", 0.8),
        ],
        visual_clues=[], merch_type_guess="", color_palette="", mood="",
    )
    result = confirm_character(profile, "")
    assert result.confirmed_character == ""


def test_confirm_character_auto_select_unknown():
    from workflows.pipeline import confirm_character

    profile = AestheticProfile(
        possible_characters=[
            CharacterCandidate("未知或变体", 0.6),
        ],
        visual_clues=[], merch_type_guess="", color_palette="", mood="",
    )
    result = confirm_character(profile, None)
    assert result.confirmed_character == ""
