import json
from unittest.mock import patch

from schemas.aesthetic import AestheticProfile
from schemas.prompt import Concept, PromptPackage


SAMPLE_PROFILE = AestheticProfile(
    character="五条悟",
    product_type="徽章",
    color_palette="蓝、白、银",
    mood="冷酷帅气",
    visual_features=["蓝眼", "白发", "黑色眼罩"],
    suggested_scene="现代都市夜景",
)

SAMPLE_VISION_RESPONSE = json.dumps(SAMPLE_PROFILE.to_dict(), ensure_ascii=False)

SAMPLE_VIBE_RESPONSE = json.dumps({
    "concepts": [
        {
            "name": "都市霓虹",
            "description": "以夜晚的霓虹灯为背景",
            "aesthetic_keywords": ["霓虹", "都市", "冷调"],
            "lighting_style": "霓虹灯光从侧面打来",
            "composition_style": "中心偏左构图",
        },
        {
            "name": "冰蓝结界",
            "description": "以冰蓝色能量结界为背景",
            "aesthetic_keywords": ["冰蓝", "能量", "结界"],
            "lighting_style": "内发光效果",
            "composition_style": "中心构图",
        },
        {
            "name": "暗黑学院",
            "description": "以哥特式学院走廊为背景",
            "aesthetic_keywords": ["哥特", "暗黑", "学院"],
            "lighting_style": "侧窗漏光",
            "composition_style": "纵深构图",
        },
    ]
}, ensure_ascii=False)

SAMPLE_PROMPT_RESPONSE = json.dumps({
    "prompt": "将背景替换为夜晚的都市霓虹场景。保持前景的徽章完整不变。",
    "negative_prompt": "变形的商品、模糊的商品边缘、商品被遮挡、低分辨率、低画质",
    "layout": "徽章居中偏左，霓虹灯光从右侧照射",
}, ensure_ascii=False)


@patch("agents.vision_agent.call_vision_llm", return_value=SAMPLE_VISION_RESPONSE)
@patch("agents.vision_agent.load_image_as_base64", return_value="fake_base64")
def test_vision_agent_analyze(mock_load, mock_llm):
    from agents.vision_agent import VisionAgent
    agent = VisionAgent()
    profile = agent.analyze("/fake/path.png")
    assert profile.character == "五条悟"
    assert profile.product_type == "徽章"
    mock_llm.assert_called_once()


@patch("agents.vision_agent.call_vision_llm", return_value="```json\n" + SAMPLE_VISION_RESPONSE + "\n```")
@patch("agents.vision_agent.load_image_as_base64", return_value="fake_base64")
def test_vision_agent_handles_code_fence(mock_load, mock_llm):
    from agents.vision_agent import VisionAgent
    agent = VisionAgent()
    profile = agent.analyze("/fake/path.png")
    assert profile.character == "五条悟"


@patch("agents.vibe_agent.call_llm", return_value=SAMPLE_VIBE_RESPONSE)
def test_vibe_agent_translate(mock_llm):
    from agents.vibe_agent import VibeAgent
    agent = VibeAgent()
    concepts = agent.translate(SAMPLE_PROFILE, "帅气一点")
    assert len(concepts) == 3
    assert concepts[0].name == "都市霓虹"


@patch("agents.prompt_agent.call_llm", return_value=SAMPLE_PROMPT_RESPONSE)
def test_prompt_agent_compose(mock_llm):
    from agents.prompt_agent import PromptAgent
    concept = Concept(
        name="都市霓虹",
        description="以夜晚的霓虹灯为背景",
        aesthetic_keywords=["霓虹", "都市", "冷调"],
        lighting_style="霓虹灯光从侧面打来",
        composition_style="中心偏左构图",
    )
    agent = PromptAgent()
    pkg = agent.compose(concept, SAMPLE_PROFILE)
    assert isinstance(pkg, PromptPackage)
    assert "背景" in pkg.prompt


@patch("agents.generate_agent.save_image_from_url", return_value="/outputs/result.png")
@patch("agents.generate_agent.call_image_edit", return_value="https://example.com/img.png")
@patch("agents.generate_agent.load_image_as_base64", return_value="fake_base64")
def test_generate_agent(mock_load, mock_edit, mock_save):
    from agents.generate_agent import GenerateAgent
    agent = GenerateAgent()
    path = agent.generate("/fake/input.png", "edit prompt", "negative prompt")
    assert path == "/outputs/result.png"
    mock_edit.assert_called_once_with(
        image_base64="fake_base64",
        prompt="edit prompt",
        negative_prompt="negative prompt",
        size="2048*2048",
    )
