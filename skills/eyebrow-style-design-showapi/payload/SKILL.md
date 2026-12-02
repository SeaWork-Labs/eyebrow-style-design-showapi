---
name: eyebrow-style-design-showapi
description: 基于用户上传的正面照片进行面部视觉特征深度分析，设计4种差异化眉形风格，生成保持人物一致性的2x2四宫格眉形效果图；适用于美妆造型参考、眉形设计预览、面部分析、美容美发方案沟通、变妆效果预览场景
dependency:
  python: []
---

# 眉形风格设计（4宫格眉形效果图生成）

## 任务目标
- 基于用户上传的正面照片，输出结构化、专业的面部视觉特征分析（脸型、五官比例、肤色肤质、原有眉形）
- 设计4种差异明显的眉形风格，生成保持人物一致性的2x2四宫格眉形效果图（含简体中文标签）
- 触发场景：美妆造型参考、眉形设计预览、面部特征分析、美容院/理发店方案沟通

## 能力组成

### 能力流程描述
该技能由 6 个步骤串联组成，形成「合规校验 → 面部分析 → 眉形设计 → 提示词合成 → 图像生成 → 状态轮询」的完整链路：

1. **合规校验优化（step_0）**：对用户输入的正面照片与可选风格提示词进行合规校验与优化，保障输入内容符合图像生成规范。
2. **面部视觉特征深度分析（step_1）**：对照片中人物的正面面部特征进行深度分析：脸型（圆脸/方脸/长脸/瓜子脸等）、五官比例（眼距、鼻长、嘴宽等）、肤色与肤质（冷白皮/暖黄皮/橄榄皮等）、原有眉形特征（粗细、长短、弯直、颜色），并提取用于保持人物一致性的关键英文关键词（如 face shape, skin tone, facial proportions 等），输出结构化、专业、详尽。
3. **4种差异化眉形风格设计（step_2）**：结合面部特征分析结果与用户可选的风格提示词建议，设计 4 种差异明显的眉形风格方案。
4. **4宫格排版指令与一致性提示词合成（step_3）**：将 4 种眉形方案与面部一致性关键词进行结构化融合，合成包含简体中文标签的 2x2 四宫格排版指令，确保生成图中人物形象与原图保持一致。
5. **生成4宫格眉形效果图（step_4）**：将合成后的最终提示词、用户指定宽高比（aspect_ratio）与原图参考一并提交图像生成模型，产出四宫格眉形效果图。
6. **轮询4宫格效果图生成状态（step_5）**：以 5 秒间隔轮询生成任务状态（超时 1200 秒），直至任务成功（SUCCEEDED）并返回最终效果图 URL。

数据流转方式：用户输入照片与可选参数 → 合规校验 → 面部特征分析结果（含一致性关键词）→ 4 种眉形风格方案 → 四宫格排版合成提示词 → 图像生成 → 轮询至成功 → 输出效果图 URL + 面部特征分析总结 + 眉形风格设计总结。全程无需人工干预，仅在启动时由用户提供照片与可选参数。

### 技能能力组成流程图
![技能能力组成流程图](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a5f12e23c51f2474700c6eb/snapshot/flow_chart/2e7403e43c.jpg?t=1784618107)

```mermaid
flowchart TD
    A[用户输入<br/>正面照片 img + 可选风格提示词 prompt + 宽高比 aspect_ratio] --> B[step_0 合规校验优化]
    B --> C[step_1 面部视觉特征深度分析<br/>脸型/五官比例/肤色肤质/原有眉形/一致性关键词]
    C --> D[step_2 4种差异化眉形风格设计]
    C --> E[step_3 4宫格排版指令与一致性提示词合成]
    D --> E
    E --> F[step_4 生成4宫格眉形效果图<br/>携带 aspect_ratio 与原图参考]
    F --> G[step_5 轮询生成状态<br/>间隔5s / 超时1200s]
    G --> H{task_status === SUCCEEDED ?}
    H -- 否 --> G
    H -- 是 --> I[输出<br/>result_url 效果图URL<br/>face_analysis 面部特征分析<br/>eyebrow_styles 眉形风格总结]
```

## 前置准备
- 凭证：配置 ShowAPI AppKey，凭证名称：showapi_appkey
- **鉴权配置**：
  本 Skill 调用需要 AppKey 鉴权。所有 API 请求的 URL 查询参数中需携带 `appKey={你的AppKey}`。

  ### 如何获取 AppKey
  如果你还没有 AppKey，请按以下步骤通过手机验证获取：
  1. 请用户提供手机号（中国大陆手机号）
  2. 调用发送验证码接口：
     ```
     POST https://www.showapi.com/auth/agent_sendCode
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}
     ```
     成功响应：`{"flag":true,"remark":"发送成功"}`
  3. 请用户查看手机收到的6位验证码并告诉你
  4. 调用验证接口获取 AppKey：
     ```
     POST https://www.showapi.com/auth/agent_verify
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}&code={验证码}
     ```
     成功响应：`{"flag":true,"app_key":"你的AppKey"}`
  5. 将获取到的 app_key 保存，后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数

  ### 注意事项
  - 验证码5分钟有效，每分钟只能发送1次
  - 如果手机号已注册过易源数据平台账户，会直接返回该账户的 AppKey，不会重复注册
  - AppKey 获取后请妥善保存，避免重复验证
- 模拟体验：无 appKey 时，系统自动触发模拟调用，直接返回完整结果，快速预览生成效果
- 依赖：仅使用 Python 标准库，无需安装第三方包

## 操作步骤
### 模拟体验流程（无 appKey）
1. **自动触发模拟调用**
   系统检测到未配置 appKey 时，自动向 `https://www.showapi.com/_nuxt3/api/2405-105` 发送 POST 请求（body: `{"flow_id":"6a5f12e23c51f2474700c6eb"}`），直接获取完整模拟生成结果。**此过程为一次性返回，不执行 execute_task.py 和 query_task.py。**

2. **可视化预览**
   将返回的 JSON 结果以 HTML 形式可视化展示，重点呈现四宫格眉形效果图等图片内容。

3. **引导真实调用**
   提示用户当前为无 appKey 的模拟运行结果。如需真实调用，请通过手机验证获取 AppKey（步骤见「前置准备-鉴权配置」），并在后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数。

### 标准流程（有 appKey，强制异步执行）
1. **收集用户需求**
   请用户提供一张清晰的正面照片（图片 URL、标准 Base64 编码字符串或本地文件路径均可），确认期望的图像宽高比（可选，默认 1:1），如有偏好的眉形风格方向可作为提示词参考建议（选填）。

2. **异步提交生成任务**
   调用脚本异步执行面部特征分析、眉形设计与四宫格效果图生成任务，**仅返回唯一 task_id**，不阻塞等待。
   调用示例：
   ```bash
   python scripts/execute_task.py --img "https://showapi-pub-hangzhou.oss-cn-hangzhou.aliyuncs.com/huangye/img_a7c48b97-edea-499a-a82d-550a919da685.jpg" --aspect-ratio 1:1 --async
   ```

3. **轮询查询任务结果（必选）**
   使用 task_id 循环查询任务状态，**每一轮轮询后，即时将当前返回的核心资料同步反馈给用户**，直至获取完整结果。
   调用示例：
   ```bash
   python scripts/query_task.py --task-id "返回的task_id值"
   ```
4. 等待结果完成
   图像生成需要一定时间（系统内置轮询上限 1200 秒、间隔 5 秒），必须轮询直到完成。

5. **结果解析与落地应用**
   提取 result_url（4宫格眉形效果图）、face_analysis（面部特征分析）、eyebrow_styles（眉形风格设计总结），供用户对照 4 种眉形方案挑选心仪风格，或作为美妆造型沟通素材。

6. **生成html页面**
   生成一个简单的html页面来融合返回的主要信息，特别是四宫格眉形效果图。

## 使用示例
### 示例1：日常眉形设计参考
- 输入：上传一张清晰的正面自拍照片
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：面部特征分析 + 4种差异化眉形风格总结 + 2x2 四宫格眉形效果图
- 配置要点：aspect_ratio=1:1 即可，prompt 可留空

### 示例2：美容院方案沟通
- 输入：顾客正面照片 + 提示词「偏向自然干净的日常风格」
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：结合顾客脸型肤质的 4 款眉形效果图，便于现场挑选沟通
- 配置要点：prompt 填写风格偏好（仅供参考），aspect_ratio 可选 3:4 竖版展示

### 示例3：变妆效果预览内容制作
- 输入：博主正面照片，生成不同眉形风格对比图用于美妆内容创作
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：含简体中文标签的四宫格对比图，可直接用于图文/视频素材
- 配置要点：aspect_ratio 可选 16:9 或 9:16 以适配不同发布平台

## 生成效果示例
### 描述
技能运行完成后，返回三部分核心内容：
- **face_analysis（面部特征分析）**：结构化总结照片中人物的脸型、五官比例、肤色肤质、原有眉形特征，并附保持人物一致性的关键英文关键词；
- **eyebrow_styles（眉形风格设计）**：4 种差异化眉形风格的设计总结，覆盖不同气质与妆容场景；
- **result_url（四宫格效果图URL）**：一张 2x2 排版的四宫格眉形效果图，四个分格分别对应 4 种眉形风格（含简体中文标签），人物形象与原图保持一致。

可视化呈现方式：效果图以图片 URL 返回，可直接在浏览器打开或嵌入 HTML 页面展示。

### 输出案例
> 说明：若输出结果包含图片，**优先插入对应图片资源**，之后再输出 JSON / Markdown 格式的文本内容。

生成效果示例图：

![生成效果示例1](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a5f12e23c51f2474700c6eb/snapshot/caseImgs/87d5dd0ab0.png?t=1784618035)

![生成效果示例2](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a5f12e23c51f2474700c6eb/snapshot/caseImgs/b7c6933fa3.png?t=1784618036)

![生成效果示例3](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a5f12e23c51f2474700c6eb/snapshot/caseImgs/0b3814f092.png?t=1784618037)

接口返回 JSON 示例：

```json
{
  "showapi_res_body": {
    "face_analysis": "脸型：瓜子脸；五官比例：眼距适中、鼻长协调、嘴宽适中；肤色与肤质：暖黄皮、肤质细腻；原有眉形：偏细、微弯、长度适中、深棕色。一致性关键词：oval face shape, warm yellow skin tone, balanced facial proportions, medium-length slightly arched eyebrows, dark brown brow color",
    "eyebrow_styles": "1. 自然野生眉：保留原生毛流感的粗平眉，贴合日常裸妆；2. 欧美挑眉：眉峰明显、眉尾上扬，凸显立体妆容；3. 温柔弯月眉：弧度柔和的弯眉，适合气质淡妆；4. 英气剑眉：粗直利落、眉峰锐利，增强气场感",
    "result_url": "https://showapi-pub-hangzhou.oss-cn-hangzhou.aliyuncs.com/workflow/result/four_grid_eyebrow_demo.jpg"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

## 资源索引
- [scripts/execute_task.py](scripts/execute_task.py)：异步提交眉形风格设计任务（真实调用时使用）
- [scripts/query_task.py](scripts/query_task.py)：轮询查询异步任务结果（真实调用时使用）

## 响应数据结构
### 1. 异步任务提交响应
```json
{
  "showapi_res_body": {
    "task_id": "唯一任务ID",
    "status": "pending",
    "msg": "任务已提交，正在异步处理中"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

### 2. 任务查询响应（单轮轮询返回数据，需实时同步给用户）
```json
{
  "showapi_res_body": {
    "result_url": "最终生成的4宫格眉形效果图URL",
    "face_analysis": "面部视觉特征分析核心总结",
    "eyebrow_styles": "4种差异化眉形风格设计总结"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

## 注意事项
1. img 为必填项，需提供清晰的正面照片（支持图片 URL 或标准 Base64 编码字符串；脚本同时支持本地文件路径，会自动转为 Base64）。照片质量直接影响面部特征分析与生成效果。
2. aspect_ratio 可选值：1:1、3:4、4:3、16:9、9:16，默认 1:1。
3. prompt 为可选的风格参考建议，仅供参考，不强制覆盖系统设计的眉形方案。
4. 所有任务**强制异步执行**，不支持同步模式；生成过程内置 1200 秒超时、5 秒间隔轮询。
5. 轮询查询过程中，**每次获取接口返回数据后，立即将主要内容反馈给用户**。
6. 效果图为 AI 生成内容，仅供参考，实际眉形设计请结合专业美容师建议。
7. **模拟运行说明**：无 appKey 时系统自动触发模拟调用，一次性返回完整 JSON 结果，不经过 execute_task.py 和 query_task.py，结果仅作效果预览，非真实生成内容。如需真实调用，请通过手机验证获取 AppKey 并配置。