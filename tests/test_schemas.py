from schemas.aesthetic import AestheticProfile, CharacterCandidate
from schemas.prompt import Concept, CompositionRules, PromptPackage


def test_character_candidate_roundtrip():
    c = CharacterCandidate(name="五条悟", confidence=0.85)
    d = c.to_dict()
    assert d == {"name": "五条悟", "confidence": 0.85}
    c2 = CharacterCandidate.from_dict(d)
    assert c2.name == "五条悟"
    assert c2.confidence == 0.85


def test_aesthetic_profile_roundtrip():
    profile = AestheticProfile(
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
    d = profile.to_dict()
    restored = AestheticProfile.from_dict(d)
    assert len(restored.possible_characters) == 2
    assert restored.possible_characters[0].name == "五条悟"
    assert restored.possible_characters[0].confidence == 0.72
    assert restored.visual_clues == ["蓝眼", "白发", "黑色眼罩"]
    assert restored.merch_type_guess == "徽章"
    assert restored.color_palette == "蓝、白、银"
    assert restored.mood == "冷酷帅气"
    assert restored.confirmed_character == "五条悟"


def test_aesthetic_profile_from_dict_ignores_extra_keys():
    data = {
        "possible_characters": [{"name": "角色A", "confidence": 0.9}],
        "visual_clues": ["线索"],
        "merch_type_guess": "立牌",
        "color_palette": "红",
        "mood": "热血",
        "extra_field": "should be ignored",
    }
    profile = AestheticProfile.from_dict(data)
    assert profile.merch_type_guess == "立牌"
    assert profile.confirmed_character == ""


def test_composition_rules_roundtrip():
    rules = CompositionRules(
        subject_priority="HIGH",
        background_priority="LOW",
        centered=True,
        occlusion_allowed=False,
    )
    d = rules.to_dict()
    restored = CompositionRules.from_dict(d)
    assert restored.subject_priority == "HIGH"
    assert restored.centered is True
    assert restored.occlusion_allowed is False


def test_composition_rules_defaults():
    rules = CompositionRules.from_dict({})
    assert rules.subject_priority == "HIGH"
    assert rules.background_priority == "LOW"
    assert rules.centered is True
    assert rules.occlusion_allowed is False


def test_concept_creation():
    rules = CompositionRules()
    concept = Concept(
        name="柔光简约",
        description="简洁柔光背景",
        aesthetic_keywords=["柔光", "简约", "干净"],
        lighting_style="柔和均匀光",
        composition_rules=rules,
        background_complexity="LOW",
    )
    assert concept.name == "柔光简约"
    assert concept.composition_rules.subject_priority == "HIGH"
    assert concept.background_complexity == "LOW"


def test_prompt_package_creation():
    pkg = PromptPackage(
        prompt="将背景替换为柔和的纯白渐变。保持前景商品完全可见。",
        negative_prompt="cluttered background, occluded subject",
        layout="商品居中占60%画面",
    )
    assert "背景" in pkg.prompt
    assert "occluded" in pkg.negative_prompt
