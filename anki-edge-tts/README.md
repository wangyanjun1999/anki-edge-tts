# Anki Edge TTS Plugin

一个使用 Microsoft Edge TTS 为 Anki 卡片批量生成语音的插件。

## 功能特点

- 🎯 **批量生成**: 在浏览界面选择多张卡片，一键批量生成语音
- 🌍 **多语言支持**: 支持中文、英文、日文、韩文等多种语言
- ⚙️ **灵活配置**: 可选择语音、语速、是否保留原文等
- 📊 **进度跟踪**: 详细的进度条和日志功能
- 🔧 **独立运行**: 自带依赖，无需额外安装

## 安装方法

1. 下载插件文件夹 `anki-edge-tts`
2. 将整个文件夹复制到 Anki 插件目录：
   - Windows: `%APPDATA%\Anki2\addons21\`
   - macOS: `~/Library/Application Support/Anki2/addons21/`
   - Linux: `~/.local/share/Anki2/addons21/`
3. 重启 Anki

## 使用方法

### 批量生成语音

1. 打开 Anki 的"浏览"界面
2. 选择要生成语音的卡片（可多选）
3. 点击菜单栏的 "Edge TTS" → "批量生成语音"
4. 在弹出的对话框中：
   - 选择包含文本的字段
   - 选择语音和语速
   - 设置其他选项
5. 点击"开始生成"

### 设置默认选项

1. 在 Anki 主界面，点击 "工具" → "Edge TTS" → "设置"
2. 配置默认语音、语速等选项
3. 点击"保存"

## 支持的语音

- **中文**: 晓晓 (zh-CN-XiaoxiaoNeural)、云希 (zh-CN-YunxiNeural)
- **英文**: Andrew (en-US-AndrewMultilingualNeural)、Ryan (en-GB-RyanNeural)
- **日文**: Nanami (ja-JP-NanamiNeural)
- **韩文**: SunHi (ko-KR-SunHiNeural)
- **法文**: Denise (fr-FR-DeniseNeural)
- **德文**: Katja (de-DE-KatjaNeural)
- **西班牙文**: Elvira (es-ES-ElviraNeural)

## 配置选项

### 语音设置
- **默认语音**: 选择默认使用的TTS语音
- **默认语速**: 设置语音播放速度 (-50% 到 +50%)

### 行为设置
- **保留原文字**: 在原文后添加音频，而不是替换
- **生成后自动播放**: 生成完成后自动播放音频
- **显示详细进度**: 显示详细的生成进度信息

### 高级设置
- **最大并发数**: 同时处理的音频生成任务数量
- **超时时间**: 单个音频生成的超时时间

## 故障排除

### 依赖安装问题
如果插件无法正常工作，可能是依赖安装失败：

1. 确保网络连接正常
2. 重启 Anki 让插件重新安装依赖
3. 查看插件日志文件：`anki-edge-tts/logs/edge_tts.log`

### 音频生成失败
- 检查文本字段是否包含有效内容
- 确认网络连接正常（Edge TTS 需要网络连接）
- 查看日志了解具体错误信息

### 性能优化
- 减少最大并发数可以降低系统负载
- 对于大量卡片，建议分批处理

## 技术信息

- **兼容版本**: Anki 25.07.5+
- **Python版本**: 3.13.5+
- **依赖库**: edge-tts 6.1.9
- **支持平台**: Windows, macOS, Linux

## 更新日志

### v1.0.0
- 初始版本发布
- 支持批量TTS生成
- 多语言语音支持
- 配置界面
- 进度跟踪和日志功能

## 许可证

本插件基于 MIT 许可证开源。

## 贡献

欢迎提交 Issue 和 Pull Request 来改进这个插件。

## 致谢

- Microsoft Edge TTS 服务
- edge-tts Python 库
- Anki 开发团队