import json
from unittest.mock import patch

from schemas.aesthetic import AestheticProfile, CharacterCandidate
from schemas.prompt import Concept, CompositionRules, PromptPackage


SAMPLE_PROFILE = AestheticProfile(
    possible_characters=[
        CharacterCandidate("五条悟", 0.72),
        CharacterCandidate("未知或变体", 0.28),
    ],
    visual_clues=["蓝眼", "白发", "黑色眼罩"],
    merch_type_guess="徽章",
    color_palette="蓝、白、银",
    mood="冷酷帅气",
    confirmed_character="五条悟",
)

SAMPLE_VISION_RESPONSE = json.dumps({
    "possible_characters": [
        {"name": "五条悟", "confidence": 0.72},
        {"name": "狗卷棘", "confidence": 0.15},
    ],
    "visual_clues": ["蓝眼", "白发", "黑色眼罩"],
    "merch_type_guess": "徽章",
    "color_palette": "蓝、白、银",
    "mood": "冷酷帅气",
}, ensure_ascii=False)

SAMPLE_VIBE_RESPONSE = json.dumps({
    "concepts": [
        {
            "name": "柔光简约",
            "description": "柔和的纯白渐变背景",
            "aesthetic_keywords": ["柔光", "简约", "干净"],
            "lighting_style": "均匀柔和的散射光",
            "composition_rules": {
                "subject_priority": "HIGH",
                "background_priority": "LOW",
                "centered": True,
                "occlusion_allowed": False,
            },
            "background_complexity": "MINIMAL",
        },
        {
            "name": "冰蓝质感",
            "description": "淡蓝色渐变配合细微纹理",
            "aesthetic_keywords": ["冰蓝", "质感", "冷调"],
            "lighting_style": "侧面冷光",
            "composition_rules": {
                "subject_priority": "HIGH",
                "background_priority": "LOW",
                "centered": True,
                "occlusion_allowed": False,
            },
            "background_complexity": "LOW",
        },
        {
            "name": "暖调散景",
            "description": "暖色调柔焦散景效果",
            "aesthetic_keywords": ["暖调", "散景", "柔焦"],
            "lighting_style": "暖色背光",
            "composition_rules": {
                "subject_priority": "HIGH",
                "background_priority": "LOW",
                "centered": True,
                "occlusion_allowed": False,
            },
            "background_complexity": "LOW",
        },
    ]
}, ensure_ascii=False)

SAMPLE_PROMPT_RESPONSE = json.dumps({
    "prompt": "将背景替换为柔和的纯白渐变。保持前景的徽章完全可见且居中。添加微弱的柔光效果。",
    "negative_prompt": "变形的商品、模糊的商品边缘、商品被遮挡、cluttered background, occluded subject, hidden object, low contrast subject, multiple focal points, background dominance, text covering subject",
    "layout": "徽章居中占画面50%，白色渐变背景均匀分布",
}, ensure_ascii=False)


@patch("agents.vision_agent.call_vision_llm", return_value=SAMPLE_VISION_RESPONSE)
@patch("agents.vision_agent.load_image_as_base64", return_value="fake_base64")
def test_vision_agent_analyze(mock_load, mock_llm):
    from agents.vision_agent import VisionAgent
    agent = VisionAgent()
    profile = agent.analyze("/fake/path.png")
    assert len(profile.possible_characters) >= 2
    assert profile.possible_characters[0].name == "五条悟"
    assert profile.possible_characters[0].confidence == 0.72
    assert profile.merch_type_guess == "徽章"
    mock_llm.assert_called_once()


@patch("agents.vision_agent.call_vision_llm", return_value="```json\n" + SAMPLE_VISION_RESPONSE + "\n```")
@patch("agents.vision_agent.load_image_as_base64", return_value="fake_base64")
def test_vision_agent_handles_code_fence(mock_load, mock_llm):
    from agents.vision_agent import VisionAgent
    agent = VisionAgent()
    profile = agent.analyze("/fake/path.png")
    assert profile.possible_characters[0].name == "五条悟"


@patch("agents.vision_agent.call_vision_llm")
@patch("agents.vision_agent.load_image_as_base64", return_value="fake_base64")
def test_vision_agent_adds_unknown_candidate(mock_load, mock_llm):
    low_conf_response = json.dumps({
        "possible_characters": [
            {"name": "角色A", "confidence": 0.4},
            {"name": "角色B", "confidence": 0.3},
        ],
        "visual_clues": ["线索"],
        "merch_type_guess": "徽章",
        "color_palette": "红",
        "mood": "热血",
    }, ensure_ascii=False)
    mock_llm.return_value = low_conf_response
    from agents.vision_agent import VisionAgent
    agent = VisionAgent()
    profile = agent.analyze("/fake/path.png")
    names = [c.name for c in profile.possible_characters]
    assert "未知或变体" in names


@patch("agents.vibe_agent.call_llm", return_value=SAMPLE_VIBE_RESPONSE)
def test_vibe_agent_translate(mock_llm):
    from agents.vibe_agent import VibeAgent
    agent = VibeAgent()
    concepts = agent.translate(SAMPLE_PROFILE, "帅气一点")
    assert len(concepts) == 3
    assert concepts[0].name == "柔光简约"
    assert concepts[0].composition_rules.subject_priority == "HIGH"
    assert concepts[0].composition_rules.occlusion_allowed is False
    assert concepts[0].background_complexity == "MINIMAL"


@patch("agents.prompt_agent.call_llm", return_value=SAMPLE_PROMPT_RESPONSE)
def test_prompt_agent_compose(mock_llm):
    from agents.prompt_agent import PromptAgent
    concept = Concept(
        name="柔光简约",
        description="柔和的纯白渐变背景",
        aesthetic_keywords=["柔光", "简约", "干净"],
        lighting_style="均匀柔和光",
        composition_rules=CompositionRules(),
        background_complexity="MINIMAL",
    )
    agent = PromptAgent()
    pkg = agent.compose(concept, SAMPLE_PROFILE)
    assert isinstance(pkg, PromptPackage)
    assert "背景" in pkg.prompt
    assert "occluded subject" in pkg.negative_prompt


@patch("agents.prompt_agent.call_llm")
def test_prompt_agent_enforces_mandatory_negatives(mock_llm):
    incomplete_response = json.dumps({
        "prompt": "将背景替换为白色。",
        "negative_prompt": "低画质",
        "layout": "居中",
    }, ensure_ascii=False)
    mock_llm.return_value = incomplete_response
    from agents.prompt_agent import PromptAgent
    concept = Concept(
        name="test",
        description="test",
        aesthetic_keywords=[],
        lighting_style="",
        composition_rules=CompositionRules(),
        background_complexity="LOW",
    )
    agent = PromptAgent()
    pkg = agent.compose(concept, SAMPLE_PROFILE)
    assert "cluttered background" in pkg.negative_prompt
    assert "occluded subject" in pkg.negative_prompt
    assert "background dominance" in pkg.negative_prompt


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
