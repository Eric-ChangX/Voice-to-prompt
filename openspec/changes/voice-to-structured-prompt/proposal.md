## Why

现有的 AI 工具使用流程中，用户需要手动输入文字 Prompt，对于口语化表达习惯的用户来说效率低下且容易遗漏要点。需要一个完全本地运行的工具，将语音输入自动转化为结构化 Prompt，降低使用门槛，同时保护隐私（无需联网或付费 API）。

## What Changes

- 新建一个 Python 桌面应用，提供语音录入和音频文件导入功能
- 集成本地 Whisper 模型（tiny/base）进行语音转文字，使用 CPU 推理
- 集成本地 Ollama 服务调用 Qwen3.5-9B MoE 模型，将口语化文本整理为结构化 Prompt
- 提供 GUI 界面，包含录音控制、文件导入、结果编辑、一键复制等功能
- 支持可配置的结构化 Prompt 模板，用户可自定义输出格式

## Capabilities

### New Capabilities
- `audio-input`: 语音输入能力，包括麦克风实时录音（开始/停止）和音频文件导入（拖拽或文件选择器）
- `speech-to-text`: 使用本地 Whisper 模型将音频转为文字，支持 tiny/base 模型切换，CPU 推理
- `text-structuring`: 调用本地 Ollama + Qwen3.5-9B 将口语化文本转化为结构化 Prompt，支持可配置模板
- `desktop-gui`: Windows 桌面 GUI，包含录音控制、文件导入、可编辑输出区域、一键复制到剪贴板

### Modified Capabilities
<!-- 无已有能力需要修改，这是全新项目 -->

## Impact

- **依赖**: Python 3.10+, openai-whisper, PyAudio/sounddevice, Ollama (本地服务), GUI 框架 (PySide6/PyQt6/tkinter)
- **系统要求**: Windows 10/11, 32GB 内存, Intel UHD 770 核显 (无独显), CPU 推理
- **外部服务**: 需要用户预先安装并启动 Ollama 服务，拉取 Qwen3.5-9B 模型
- **代码结构**: 全新项目，不影响现有代码
