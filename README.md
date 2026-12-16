# Planetes Renderer · V6

> **请自备有权使用的 MP3 文件。** 本项目不提供原曲、成品 MV 或音乐下载链接。默认文件名为 `Planetes - EGOIST.mp3`，也可用 `--audio` 指定路径。MIT 许可仅适用于原创代码。公开发布渲染成品前，请自行确认音乐、歌词及其他素材的使用授权。

两只机械燕隔海收听同一段讯号。这个为 EGOIST《Planetes》制作的项目用 Python 和 GLSL 生成机械燕、海面、星空和手写字，并在 91 个镜头中按音乐时间轴合成画面。原版输出为 1920 × 1080、60 fps，共 22,055 帧。

## 运行

制作环境使用 Python 3.14.10 和 RTX 3060 Laptop。需要支持 OpenGL 3.3 的驱动，并将 ffmpeg 和 ffprobe 加入 PATH。时间轴按 367.573333 秒的原版音频设计。

先在仓库根目录试渲染前 3 秒。

~~~powershell
python -m pip install -r requirements.txt
python make_mv.py --audio "Planetes - EGOIST.mp3" --duration 3 --output preview.mp4
~~~

按 V6 参数渲染全片并检查编码与同步。

~~~powershell
python make_mv.py --audio "Planetes - EGOIST.mp3" --encoder libx264 --preset slow --crf 14 --output candidate.mp4
python check_master.py candidate.mp4 --audio "Planetes - EGOIST.mp3"
~~~

## 字幕

默认渲染保留片名和手写动画。要加载自己有权使用的字幕，请在根目录放置 UTF-8 编码的 subtitles.json。每行依次为起止秒数、日文、中文和可选的回应时间。断句与强调字按秒数索引，时间须与 film/lettering.py 中的 PLACEMENT 一致。中文仅作制作记录。

~~~json
{
  "lines": [[23.42, 28.71, "星空", "星空"]],
  "breaks": {},
  "accents": {"23.42": "星"}
}
~~~

## 源码与素材

- film/kinetic/score.py 编排镜头，aviary.py 建模，renderer.py 调用 gl/ 内的着色器。
- ocean.py 生成海浪。film/handwriting.py 和 film/lettering.py 控制笔迹和排字。
- 原创代码采用 MIT 许可。字体 Cormorant Garamond、Shippori Mincho 和 Yuji Syuku 各自遵循随附的 OFL.txt。
- film/art/ 中 heavens 源自 NASA SVS Deep Star Maps 2020（4851），luna 源自 NASA LRO（4720），planet 使用 NASA Blue Marble（2004 年 7 月）和 Black Marble（2016），cassini 采样自 Cassini PIA11142（NASA/JPL/Space Science Institute）。这些素材沿用原来源的使用条件。weather 由程序生成。
- 音乐、歌词和译文的权利归各自权利人所有。公开仓库仅提供渲染所需的代码与视觉资源。
