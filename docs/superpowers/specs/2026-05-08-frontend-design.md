# merchpic 前端界面设计文档

## 概述

为 merchpic（谷子营业图生成系统）构建一个 React 前端界面，使用 Step Wizard 分步引导用户完成从上传谷子照片到获取营业图的全流程。界面风格为"柔光淡彩"二次元风——浅色渐变底 + 毛玻璃卡片 + 淡紫粉点缀，含蓄不花哨。全中文界面。

**定位：** 优先作为 Demo 展示，架构上为未来公开服务留余地。

**Tech Stack：** React + Vite + Tailwind CSS + shadcn/ui，项目放在 `web/` 子目录。

---

## 用户流程

四步 Step Wizard，每步全屏展示，顶部进度指示器标记当前位置。

### 步骤 1：上传谷子照片

- 全屏居中的上传区（支持拖拽 + 点击选择）
- 接受 JPG / PNG 格式
- 描述输入框（可选）：用户输入风格偏好，如"帅气一点"、"可爱风"
- Toggle 开关："我要确认角色"（默认关闭）
  - 关闭：自动选择最高置信度角色，跳过步骤 2
  - 开启：进入步骤 2 让用户手动确认
- 上传后调用 `POST /analyze`，获取 `image_id` + `aesthetic_profile`

### 步骤 2：确认角色（可选）

- 仅在步骤 1 开启 toggle 时出现
- 展示上传图片预览（小缩略图）
- 候选角色卡片：显示角色名 + 置信度百分比，点击选中
- 手动输入框：用户可输入自定义角色名
- "跳过"按钮：进入通用美学模式（confirmed_character = ""）
- "确认"按钮：使用选中/输入的角色名
- 确认后调用 `POST /concepts`（新端点），获取 3 个概念方案

### 步骤 3：选择风格方案

- 展示 3 张概念卡片，每张包含：
  - Emoji 图标（前端根据关键词自动匹配或使用默认）
  - 概念名称
  - 概念描述
  - 背景复杂度标签（MINIMAL / LOW / VERY_LOW）
- 点击选中一个卡片
- "开始生成"按钮 → 调用 `POST /generate`
- 展示 loading 状态（生成可能需要几秒到十几秒）

### 步骤 4：查看结果

- 原图 vs 生成图并排对比
- 操作按钮：
  - "下载图片"：下载生成的营业图
  - "换个方案"：返回步骤 3 选另一个概念重新生成
  - "重新开始"：返回步骤 1

---

## 视觉风格

**柔光淡彩（含蓄二次元风）：**
- 背景：浅色多色渐变（`#f5f0ff` → `#e8f4f8` → `#fdf2f8`，淡紫-淡蓝-淡粉）
- 卡片/容器：白色半透明毛玻璃（`rgba(255,255,255,0.65)` + `backdrop-filter: blur(8px)`）
- 边框：淡紫色微弱边框（`rgba(167,139,250,0.2)`）
- 主色调：紫色渐变（`#7c3aed` → `#c084fc`）
- 文字：深灰 `#374151`，次要文字 `#6b7280` / `#9ca3af`
- 按钮：紫色渐变填充（主操作）/ 白色半透明（次要操作）
- 圆角：卡片 12-16px，按钮 8px
- 不使用复杂动画或粒子效果，保持克制

**进度指示器：**
- 顶部导航栏，左侧 logo "merchpic"，右侧步骤指示
- 当前步骤：紫色实心 `● 步骤名`
- 已完成步骤：绿色 `✓ 步骤名`
- 未到步骤：灰色 `○ 步骤名`

---

## API 交互

后端需要新增 `POST /concepts` 端点。完整 API 调用路径：

| 步骤 | 端点 | 请求 | 响应 |
|------|------|------|------|
| 1. 上传 | `POST /analyze` | `image: File` | `{image_id, aesthetic_profile}` |
| 2. 确认角色 | `POST /concepts` (新) | `image_id, confirmed_character, message` | `{concepts: [...]}` |
| 3. 生成 | `POST /generate` | `image_id, confirmed_character, concept_index, message` | `{image_path, ...}` |

跳过角色确认时：步骤 1 完成后，前端自动选最高置信度角色，直接调 `/concepts` + 展示步骤 3。

---

## 前端架构

```
web/
├── index.html
├── package.json
├── vite.config.ts
├── tailwind.config.ts
├── tsconfig.json
├── components.json          # shadcn/ui config
├── src/
│   ├── main.tsx
│   ├── App.tsx              # Step Wizard 主容器 + 状态管理
│   ├── globals.css          # Tailwind base + 自定义渐变/毛玻璃
│   ├── lib/
│   │   ├── utils.ts         # shadcn cn() utility
│   │   └── api.ts           # API 调用封装（analyze, concepts, generate）
│   ├── components/
│   │   ├── ui/              # shadcn/ui 组件
│   │   ├── StepIndicator.tsx    # 顶部进度指示器
│   │   ├── UploadStep.tsx       # 步骤1: 上传
│   │   ├── ConfirmStep.tsx      # 步骤2: 确认角色
│   │   ├── ConceptStep.tsx      # 步骤3: 选择风格
│   │   └── ResultStep.tsx       # 步骤4: 查看结果
│   └── hooks/
│       └── usePipeline.ts   # 管理整个流程状态的 hook
```

**状态管理：** 单个 `usePipeline` hook 管理全流程状态（当前步骤、image_id、profile、concepts、result），不引入 Redux 等额外状态库。

**API 封装：** `api.ts` 封装 3 个异步函数，统一错误处理，baseURL 可配置（开发时指向 `localhost:8000`）。

---

## 后端新增端点

`POST /concepts`：

```python
@router.post("/concepts")
async def get_concepts(
    image_id: str = Form(...),
    confirmed_character: str = Form(default=""),
    message: str = Form(default=""),
):
    # 1. 从 image_id 恢复 profile (重新读 01_aesthetic_profile.json 或重新 analyze)
    # 2. 设置 confirmed_character
    # 3. 调用 VibeAgent.translate() 获取 3 个概念
    # 4. 返回 concepts
```

同时更新 `POST /generate` 使其接受已知的 `confirmed_character` 和 `concept_index`，跳过 VisionAgent 和 VibeAgent（直接用已缓存的 profile + 指定概念生成）。

---

## 开发运行

```bash
cd web && npm install && npm run dev
# 前端: http://localhost:5173
# 后端: uvicorn app.main:app --reload (port 8000)
# Vite 配置 proxy 转发 /api/* 到 localhost:8000
```

---

## 验证标准

1. `npm run dev` 启动前端，能看到上传界面
2. 上传图片 → 调用 /analyze → 成功进入下一步
3. 确认角色 → 调用 /concepts → 展示 3 个概念
4. 选择概念 → 调用 /generate → 展示原图 vs 生成图对比
5. 下载、换方案、重新开始按钮均可正常工作
6. 全中文界面，视觉风格符合柔光淡彩设计
