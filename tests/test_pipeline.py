import os
import tempfile
from unittest.mock import patch

from schemas.aesthetic import AestheticProfile
from schemas.prompt import Concept, PromptPackage


MOCK_PROFILE = AestheticProfile(
    character="角色A",
    product_type="立牌",
    color_palette="蓝、白",
    mood="清新",
    visual_features=["特征1"],
    suggested_scene="花园",
)

MOCK_CONCEPTS = [
    Concept("花园清晨", "清晨花园", ["花", "露珠"], "晨光", "中心构图"),
    Concept("星空夜色", "星空背景", ["星星", "夜空"], "月光", "仰视构图"),
    Concept("都市日落", "都市背景", ["建筑", "日落"], "暖光", "广角构图"),
]

MOCK_PROMPT_PKG = PromptPackage(
    prompt="将背景替换为清晨花园",
    negative_prompt="低画质",
    layout="中心构图",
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
        result = run_pipeline("/fake/input.png", "好看的", output_dir=tmpdir)

        assert result["image_path"] == "/tmp/result.png"
        assert result["aesthetic_profile"]["character"] == "角色A"
        assert len(result["concepts"]) == 3
        assert result["selected_concept"]["name"] == "花园清晨"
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
        result = run_pipeline("/fake/input.png", concept_index=2, output_dir=tmpdir)
        assert result["selected_concept"]["name"] == "都市日落"
