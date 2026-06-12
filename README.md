# 🎵 Transmidi a MP3 to MIDI Converter

一个基于 `basic-pitch` 的图形化工具，可将 MP3、WAV、FLAC、M4A 等常见音频文件转换为 MIDI 格式，并支持导出 MusicXML 乐谱与 ABC 乐串代码（适合 Warframe 三线琴等场景）。

## ✨ 功能特性

- 一键转换音频 → MIDI（使用 Spotify 开源模型 `basic-pitch`）
- 三个可调节参数（起始检测阈值、帧检测阈值、最小音符长度），灵活控制转换精度
- 可选择输出目录，自定义 MIDI 文件保存位置
- 图形界面（基于 tkinter），无需命令行操作
- 转换过程在后台线程运行，界面不卡顿
- 支持批量格式：`.mp3`, `.wav`, `.flac`, `.m4a`

## 💻 系统要求

- **操作系统**：Windows（macOS / Linux 亦可运行，但需要自行测试）
- **Python**：3.10 或 3.11（推荐）
- **FFmpeg**：用于解码 MP3 等格式（见下方安装说明）

- 2. 创建并激活虚拟环境（推荐）
bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate

3. 安装 Python 依赖
pip install -r requirements.txt

requirements.txt 内容示例：
basic-pitch[onnx] >= 0.4.0
4. 安装 FFmpeg（必须）
Windows：

下载 FFmpeg Windows Build（选择 ffmpeg-release-full.7z）

解压到 C:\ffmpeg

将 C:\ffmpeg\bin 添加到系统环境变量 PATH 中

验证：打开新终端，输入 ffmpeg -version 显示版本信息即成功

macOS：

brew install ffmpeg
Linux (Ubuntu/Debian)：
sudo apt update && sudo apt install ffmpeg

🖥️ 使用方法
在虚拟环境激活状态下运行：

python gui_app.py
程序窗口打开后：

点击「浏览」选择音频文件

根据需要调整三个参数（可保持默认）

选择输出文件夹

点击「开始转换」，等待数十秒

转换成功后，输出目录下会生成同名的 .mid 文件

📦 打包成独立 exe（可选）
如果你想得到一个无需 Python 环境即可运行的 .exe 文件，可以使用 PyInstaller 打包。

步骤
安装 PyInstaller：

pip install pyinstaller
执行打包命令（注意模型数据路径需正确指向虚拟环境中的 basic_pitch/saved_models）：

pyinstaller --onedir --windowed --name=MP3toMIDI ^
    --add-data "venv\Lib\site-packages\basic_pitch\saved_models\icassp_2022;basic_pitch/saved_models/icassp_2022" ^
    gui_app.py
若使用 ONNX 后端，无需 --hidden-import=tensorflow，体积更小。

打包完成后，可执行文件位于 dist\MP3toMIDI\MP3toMIDI.exe。

注意：打包后的 exe 仍需要系统的 FFmpeg 支持（建议将其与程序一同分发或提示用户安装）。

🔧 参数说明
参数	含义	取值范围	默认值	调节建议
起始检测阈值 (onset_threshold)	模型判断音符“开始”的敏感度。值越高，越不容易误触发，但可能漏掉弱起音符。	0.1 – 1.0	0.5	背景噪音大时调高；音头清晰时调低。
帧检测阈值 (frame_threshold)	音符“持续”的门槛。值越高，音符更容易被切断；值越低，音符更容易连成长音。	0.1 – 1.0	0.3	需要断开感强的音乐调高；连续旋律调低。
最小音符长度 (minimum_note_length)	过滤短于该毫秒数的音符，用于去除杂音。	20 – 200 (ms)	58	杂音多时调高；细节多时调低。
📄 许可证
本项目采用 MIT License，你可以自由使用、修改和分发。

🙏 致谢
basic-pitch – Spotify 开源的音频转 MIDI 库

music21 – 用于乐谱与 ABC 导出的扩展库（可选）
