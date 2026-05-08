# merchpic - 谷子营业图生成系统

AI 驱动的谷子（二次元周边商品）营业图自动生成工具。上传谷子照片，自动分析并生成适合社交媒体发布的宣传图。

## 安装

```bash
pip install -r requirements.txt
cp .env.example .env
# 编辑 .env 填入 DASHSCOPE_API_KEY
```

## 使用

### 命令行

```bash
python playground/test_pipeline.py <图片路径> [可选的描述文字]
```

### API

```bash
uvicorn app.main:app --reload
curl -X POST http://localhost:8000/generate -F "image=@my_merch.png" -F "message=帅气一点"
```

## Pipeline

1. **VisionAgent** — 分析谷子照片（角色、商品类型、配色、氛围）
2. **VibeAgent** — 生成 3 个风格概念方案
3. **PromptAgent** — 将概念转化为图像编辑指令
4. **GenerateAgent** — 调用 qwen-image-2.0-pro 编辑背景
