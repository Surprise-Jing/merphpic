# merchPic

<div align="center">
  <img src="./pics/icon.png" width="180" alt="merchpic logo" />

  <p><strong>谷子照片 → 多智能体协作 → 营业图成片</strong></p>
  <p>一个基于多 Agent 协作的 AI 谷子（二次元周边）营业图生成系统。</p>

  <p>
    <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+" />
    <img src="https://img.shields.io/badge/FastAPI-0.104+-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI" />
    <img src="https://img.shields.io/badge/React-18-61DAFB?style=flat-square&logo=react&logoColor=111827" alt="React 18" />
    <img src="https://img.shields.io/badge/Qwen-VL%20%7C%20Max%20%7C%20Image-6D28D9?style=flat-square" alt="Qwen Models" />
    <img src="https://img.shields.io/badge/Version-v0-orange?style=flat-square" alt="v0" />
  </p>

  <p>
    <a href="#快速开始">快速开始</a> ·
    <a href="#界面预览">界面预览</a> ·
    <a href="#多-agent-架构">多 Agent 架构</a> ·
    <a href="#技术栈">技术栈</a> ·
    <a href="#路线图">路线图</a>
  </p>
</div>

merchpic 让你随手拍的谷子变成能在社交网络发布的营业图。用户只需上传一张谷子照片，系统自动完成 **视觉分析 → 角色识别 → 风格策划 → Prompt 工程 → 图像生成** 的完整链路，输出一张适合社交平台发布的营业图。

> [!NOTE]
> 当前为 **v0 迭代开发版本**，核心链路已跑通，正在持续优化中。
> 欢迎试用和反馈，但部分功能尚未完善。

## 你能看到什么

- 4-Agent 协作完成从照片分析到图像生成的完整 pipeline
- 用户可确认 / 修正 AI 识别的角色，避免识别错误影响最终效果
- 3 种风格方案供用户选择，每种都遵循"商品优先、背景辅助"的产品摄影原则
- React 前端 Step Wizard 交互，全中文界面

## 界面预览

<table>
  <tr>
    <td align="center" width="50%">
      <img src="./pics/demo/generate.png" alt="风格选择与生成" />
      <br />
      <sub><strong>风格选择 · 3 种方案一键生成</strong></sub>
    </td>
    <td align="center" width="50%">
      <img src="./pics/demo/result.png" alt="生成结果对比" />
      <br />
      <sub><strong>结果对比 · 原图 vs 营业图</strong></sub>
    </td>
  </tr>
</table>

## 多 Agent 架构

merchpic 的核心是 4 个专职 Agent 的流水线协作，每个 Agent 只负责一件事：

```
┌─────────────────────────────────────────────────────────────────┐
│                        merchpic Pipeline                        │
│                                                                 │
│  ┌─────────────┐    ┌──────────────┐    ┌──────────────┐        │
│  │ VisionAgent │───▶│  VibeAgent   │───▶│ PromptAgent  │──┐     │
│  │ (视觉分析)   │    │ (风格策划)    │    │ (Prompt工程)  │  │     │
│  └─────────────┘    └──────────────┘    └──────────────┘  │     │
│        │                                                  ▼     │
│        │              用户确认角色              ┌──────────────┐  │
│        └──────────────────┘                   │GenerateAgent │  │
│                                               │  (图像生成)   │  │
│                                               └──────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

### Agent 1: VisionAgent — 视觉分析

**模型**: `qwen-vl-max`（通义千问视觉大模型）

VisionAgent 接收用户上传的谷子照片，提取结构化的视觉信息。与大多数系统直接输出"这是某角色"不同，VisionAgent **不做最终角色判定**，而是返回 2-3 个候选角色及置信度：

```json
{
  "possible_characters": [
    { "name": "五条悟", "confidence": 0.85 },
    { "name": "夏油杰", "confidence": 0.35 }
  ],
  "visual_clues": ["白色短发", "蓝色眼罩", "深色制服"],
  "merch_type_guess": "亚克力立牌",
  "color_palette": "冰川蓝、墨黑、银白",
  "mood": "冷酷帅气"
}
```

**为什么不直接判定角色？** 二次元谷子经常有风格化变体（Q版、换装、同人画风），LLM 对这些变体的识别置信度不高。让用户参与确认，比让 AI 猜错后生成不相关的背景要好得多。

代码层面还有一道兜底：如果所有候选的置信度都低于 0.75，会自动追加一个"未知或变体"选项，避免强行给出错误判定。

### Agent 2: VibeAgent — 风格策划

**模型**: `qwen-max`（通义千问文本大模型）

VibeAgent 根据视觉分析结果和用户输入的风格偏好，构思 **3 个差异化的产品摄影方案**。每个方案都包含严格的构图规则：

```json
{
  "name": "柔光梦幻",
  "description": "以柔和散景和淡粉渐变为背景，突出立牌的透明质感",
  "aesthetic_keywords": ["柔光", "散景", "梦幻"],
  "lighting_style": "45度侧顶光，柔和漫反射",
  "composition_rules": {
    "subject_priority": "HIGH",
    "background_priority": "LOW",
    "centered": true,
    "occlusion_allowed": false
  },
  "background_complexity": "LOW"
}
```

**核心约束**：`subject_priority` 必须为 HIGH，`occlusion_allowed` 必须为 false，`background_complexity` 只能是 LOW / VERY_LOW / MINIMAL。这些规则在代码层面强制执行，不完全依赖 LLM 的遵从性。

### Agent 3: PromptAgent — Prompt 工程

**模型**: `qwen-max`

PromptAgent 将选中的风格方案转化为图像编辑指令，采用 **三层优先级结构**：

| 层级 | 名称 | 作用 |
|------|------|------|
| 第一层 | **SUBJECT LOCK** | 商品是唯一视觉焦点，完全可见，不可被遮挡 |
| 第二层 | **COMPOSITION CONTROL** | 商品占画面 40-60%，居中取景，产品摄影风格 |
| 第三层 | **BACKGROUND DOWNGRADE** | 背景低细节、低复杂度，仅起辅助作用 |

输出包含正向 prompt、负面 prompt 和构图说明。代码层面会强制注入 7 项必备负面提示词（`cluttered background`, `occluded subject`, `hidden object` 等），作为 LLM 输出之外的双重保险。

### Agent 4: GenerateAgent — 图像生成

**模型**: `qwen-image-2.0-pro`（通义万相图像编辑模型）

GenerateAgent 接收原始图片和生成的 prompt，调用图像编辑 API 生成最终营业图。生成的图片以 2048x2048 分辨率输出，保留原始谷子商品，仅替换/美化背景。

### 为什么是 4 个 Agent 而不是 1 个？

单一 LLM 调用虽然代码更简单，但实践中有三个问题：

1. **职责耦合**：视觉分析和 prompt 生成对 LLM 的要求完全不同（视觉理解 vs 文本创作），拆分后每个 Agent 可以用最合适的模型和 prompt 策略
2. **可调试性**：pipeline 每一步都输出中间产物（JSON artifacts），出了问题可以精确定位是哪个 Agent 的输出有问题
3. **用户介入点**：拆分后自然形成"分析 → 确认 → 选择 → 生成"的交互流，让用户在关键节点（角色确认、风格选择）有介入机会

## 项目结构

```
merchpic/
├── agents/                    # 4 个专职 Agent
│   ├── vision_agent.py        #   视觉分析（qwen-vl-max）
│   ├── vibe_agent.py          #   风格策划（qwen-max）
│   ├── prompt_agent.py        #   Prompt 工程（qwen-max）
│   ├── generate_agent.py      #   图像生成（qwen-image-2.0-pro）
│   └── system_prompts/        #   各 Agent 的 system prompt
│       ├── vision.txt
│       ├── vibe.txt
│       └── prompt.txt
├── schemas/                   # 数据模型
│   ├── aesthetic.py            #   AestheticProfile, CharacterCandidate
│   └── prompt.py              #   Concept, CompositionRules, PromptPackage
├── workflows/
│   └── pipeline.py            # Pipeline 编排（analyze → confirm → generate）
├── tools/
│   ├── llm.py                 # LLM 调用封装（DashScope API）
│   └── image_tools.py         # 图片工具（base64 编码、下载保存）
├── app/
│   ├── main.py                # FastAPI 入口
│   └── api.py                 # REST API（/analyze, /concepts, /generate）
├── web/                       # React 前端
│   └── src/
│       ├── App.tsx             #   Step Wizard 主页面
│       ├── components/         #   UploadStep, ConfirmStep, ConceptStep, ResultStep
│       ├── hooks/usePipeline.ts#   Pipeline 状态管理
│       └── lib/api.ts          #   API 客户端
├── tests/                     # 测试
├── outputs/                   # 生成产物（图片 + JSON artifacts）
├── requirements.txt
└── .env.example
```

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | React 18 + TypeScript + Vite 6 + Tailwind CSS |
| 后端 | FastAPI + Uvicorn |
| 视觉模型 | Qwen-VL-Max（通义千问视觉） |
| 文本模型 | Qwen-Max（通义千问） |
| 图像生成 | Qwen-Image-2.0-Pro（通义万相） |
| API | 阿里云 DashScope（OpenAI 兼容模式） |

## 快速开始

### 前置条件

- Python 3.10+
- Node.js 18+
- [阿里云 DashScope API Key](https://dashscope.console.aliyun.com/)

### 安装

```bash
git clone https://github.com/Surprise-Jing/merchpic.git
cd merchpic

# 配置 API Key
cp .env.example .env
# 编辑 .env，填入你的 DASHSCOPE_API_KEY

# 后端依赖
pip install -r requirements.txt

# 前端依赖
cd web
npm install
```

### 启动

```bash
# 终端 1 — 后端
python app/main.py
# Uvicorn running on http://0.0.0.0:8001

# 终端 2 — 前端
cd web
npm run dev
# http://localhost:5173
```

打开 `http://localhost:5173`，上传一张谷子照片即可开始。

### 常用命令

```bash
# 运行测试
pytest -v

# 前端类型检查
cd web && npx tsc --noEmit

# 前端构建
cd web && npm run build
```

## API

| 端点 | 方法 | 说明 |
|------|------|------|
| `/analyze` | POST | 上传图片，返回视觉分析结果和角色候选 |
| `/concepts` | POST | 根据确认的角色和风格偏好，生成 3 个方案 |
| `/generate` | POST | 选择方案后生成最终营业图 |
| `/docs` | GET | Swagger 交互式 API 文档 |

## 路线图

- [x] **v0** — 核心链路跑通：4-Agent Pipeline + React Step Wizard
- [ ] **v1** — 优化生成质量：更精细的构图控制、多轮生成对比
- [ ] **v2** — 批量处理：一次上传多张谷子，批量出图
- [ ] **v3** — 模板系统：保存 / 复用成功的风格方案

## License

MIT
