from schemas.aesthetic import AestheticProfile
from schemas.prompt import Concept, PromptPackage


def test_aesthetic_profile_roundtrip():
    profile = AestheticProfile(
        character="初音ミク",
        product_type="亚克力立牌",
        color_palette="蓝绿、白、粉",
        mood="活泼可爱",
        visual_features=["双马尾", "舞台灯光"],
        suggested_scene="演唱会舞台背景",
    )
    d = profile.to_dict()
    restored = AestheticProfile.from_dict(d)
    assert restored == profile


def test_aesthetic_profile_from_dict_ignores_extra_keys():
    data = {
        "character": "test",
        "product_type": "badge",
        "color_palette": "red",
        "mood": "happy",
        "extra_field": "should be ignored",
    }
    profile = AestheticProfile.from_dict(data)
    assert profile.character == "test"


def test_concept_creation():
    concept = Concept(
        name="梦幻星空",
        description="以深蓝色星空为背景",
        aesthetic_keywords=["星空", "梦幻", "闪光"],
        lighting_style="柔和的星光散射",
        composition_style="中心构图",
    )
    assert concept.name == "梦幻星空"
    assert len(concept.aesthetic_keywords) == 3


def test_prompt_package_creation():
    pkg = PromptPackage(
        prompt="将背景替换为梦幻星空",
        negative_prompt="低分辨率，模糊",
        layout="商品居中，背景全覆盖",
    )
    assert "星空" in pkg.prompt
