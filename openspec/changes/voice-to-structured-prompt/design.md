## Context

本项目为全新 Windows 桌面应用，目标是将语音输入转化为结构化 Prompt。用户硬件为 Intel UHD 770 核显 + 32GB 内存，无独显，因此所有 AI 推理必须基于 CPU。项目完全本地运行，不依赖任何付费 API。

## Goals / Non-Goals

**Goals:**
- 提供简洁易用的桌面 GUI，支持录音和文件导入两种语音输入方式
- 使用本地 Whisper 模型实现语音转文字（CPU 推理）
- 通过 Ollama 本地服务调用 LLM 将口语化文本转为结构化 Prompt
- 支持用户自定义结构化模板
- 一键复制结果到剪贴板

**Non-Goals:**
- 不支持实时流式转录（先录完再转）
- 不提供云端部署或 Web 版本
- 不做 GPU 加速优化（当前硬件无独显）
- 不实现 Prompt 自动发送到其他 AI 工具（仅复制粘贴）
- 不做多语言 UI（界面中文为主）

## Decisions

### 1. GUI 框架：PySide6

**选择**: PySide6 (Qt for Python)
**替代方案**: tkinter, PyQt6, Dear PyGui
**理由**:
- PySide6 是 Qt 官方 Python 绑定，LGPL 许可证，商用无限制
- 相比 tkinter 提供更现代的 UI 组件和更好的拖拽支持
- 相比 PyQt6 许可证更宽松（LGPL vs GPL）
- 成熟的跨平台方案，Windows 上表现稳定

### 2. 音频录制：sounddevice + soundfile

**选择**: sounddevice 库录音，soundfile 库保存
**替代方案**: PyAudio, python-sounddevice
**理由**:
- sounddevice 基于 PortAudio，API 更 Pythonic
- 无需手动编译（PyAudio 在 Windows 上常有编译问题）
- soundfile 支持 WAV 格式，与 Whisper 输入格式兼容

### 3. 语音识别：openai-whisper (本地)

**选择**: openai-whisper 包，使用 tiny 或 base 模型
**替代方案**: faster-whisper, whisper.cpp
**理由**:
- 官方 openai-whisper 包稳定，API 简单
- tiny 模型 ~75MB，base 模型 ~145MB，内存占用可控
- CPU 推理下 tiny 模型转录速度可接受（约为实时的 2-4 倍）
- 如后续发现性能不足，可切换到 faster-whisper（CTranslate2 后端，CPU 性能更优）

### 4. LLM 推理：Ollama 本地服务

**选择**: 通过 Ollama REST API 调用本地 Qwen3.5-9B MoE 模型
**替代方案**: llama.cpp 直接集成, vLLM
**理由**:
- Ollama 提供开箱即用的模型管理和 REST API
- 用户可独立管理模型版本和更新
- REST API 接口简单，`POST /api/generate` 即可
- 解耦 LLM 服务和应用本身，便于用户更换模型

### 5. 应用架构：单进程 + 线程池

**选择**: 主线程运行 GUI，耗时任务（录音、转录、LLM 调用）放入 QThread/线程池
**理由**:
- 避免 GUI 阻塞，保持界面响应
- 录音使用独立线程持续采集音频数据
- 转录和 LLM 调用使用 QThread，通过信号槽机制更新 UI

### 6. 项目结构

```
src/
  main.py              # 入口
  ui/
    main_window.py     # 主窗口
    widgets.py         # 自定义组件
  core/
    audio_recorder.py  # 录音逻辑
    transcriber.py     # Whisper 转录
    structurer.py      # LLM 结构化
    template_manager.py # 模板管理
  config/
    settings.py        # 配置管理
    templates/          # 默认模板
```

## Risks / Trade-offs

- **[CPU 推理速度慢]** → Whisper tiny 模型在 CPU 上转录 1 分钟音频约需 2-4 分钟。缓解：UI 显示进度指示，后续可切换 faster-whisper 提速
- **[Ollama 服务依赖]** → 用户需自行安装 Ollama 并拉取模型。缓解：应用启动时检测 Ollama 服务状态，给出安装引导提示
- **[Qwen3.5-9B 内存占用]** → 9B MoE 模型约需 6-8GB 内存。32GB 系统可承受，但与 Whisper 同时运行需注意。缓解：转录和 LLM 调用串行执行，不同时占用
- **[音频设备兼容性]** → 不同 Windows 系统的麦克风设备可能有差异。缓解：提供设备选择下拉框，默认使用系统默认设备
