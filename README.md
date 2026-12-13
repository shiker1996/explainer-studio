# Explainer Studio

**简体中文** · [English](README.en.md)

给 Codex 使用的中文科普视频制作技能。把一个主题做成可编辑的竖屏工程，先审文案，再看样片，最后交付带旁白的 MP4 和独立 SRT。三维镜头使用 Blender Cycles，文字、图表、字幕和合成使用 Remotion。纯二维视频可以跳过 Blender。

## 安装

下载并解压仓库，或克隆后进入含 install.py 的目录。准备 Python 3.11 或以上版本（含 pip 与 venv）、Node.js 20 或以上版本、npm、FFmpeg 和 ffprobe。安装中文字体，确保 Chrome 可用或允许 Remotion 下载浏览器。三维制作建议 Blender 5.3。Krita 只用于编辑贴图。

用下面的命令创建一个独立工作区。已有项目可以把最后的路径换成项目根目录。

~~~powershell
python install.py ../video-workspace
~~~

macOS、Linux 可将 python 换为 python3。命令将技能复制到目标的 .agents/skills/explainer-studio，并在 .explainer-studio/venv 内安装 Python 包。不会修改全局 Python、工作区指令或 Codex 配置。已有同名技能时安装器停止，避免覆盖本地修改。安装完成后源仓库可移走。

用 Codex 打开 **video-workspace**，新建对话，输入这段话。

> $explainer-studio 做一条中文竖屏科普，解释为什么手机在地下车库容易没信号。用一个电梯进出场景贯穿，先给我规格和选题方案。

Codex 从工作区的 .agents/skills 发现技能。若没有出现，请核对打开的目录并重启 Codex。参见 [Codex Skills](https://developers.openai.com/codex/skills/)。

## 使用和边界

- 以 720×1280、30 fps、云希原速为默认配置。用户确认需求、文案、配音偏好与样片后继续。项目保存在目标工作区 outputs 下。
- 这是给智能体使用的创作工作流。Codex 依据选题创作旁白、分镜、动画代码和需要的三维工程。安装命令只准备环境。模板自带手册、周报夹、插件盒、接头和摄影棚灯光，未附个人头像、历史成片或账号凭据。
- 首次安装从 PyPI 获取依赖，首次合成前从 npm 安装锁定依赖。默认 Edge TTS 将旁白发送给微软服务。私密内容请改用自备音轨，遵循[制作说明](skills/explainer-studio/references/production.md)。
- 项目角色和片尾可在 studio.json 修改。通过 BLENDER_BIN 和 REMOTION_BROWSER_EXECUTABLE 指定本机程序。只渲染可信来源的工程和脚本。
- 默认使用命令行记录工作进度，无需 MCP 或旧版 Anything2Explainer。可选 MCP 和 CLI 共用一份 workflow/studio.json。

## 可选 MCP

首次安装时使用 python install.py ../video-workspace --mcp。将终端打印的配置段合并到目标工作区的 .codex/config.toml，保留原有配置。仅在可信工作区启用。若已经基础安装，先用目标虚拟环境的 Python 执行 -m pip install "mcp>=1,<2"，然后用下面的检查命令追加 --mcp 打印配置。工作区移动后请重建虚拟环境并更新绝对路径。参见 [Codex MCP](https://developers.openai.com/codex/mcp/)。

## 验证安装

在仓库根目录执行。第二条会在临时目录安装前端依赖，生成 5 秒的无旁白测试视频并检查音轨、字幕和片尾，结束后清理临时文件。去掉 --render 可只检查流程控制。

~~~powershell
python install.py ../video-workspace --check
../video-workspace/.explainer-studio/venv/Scripts/python.exe -X utf8 tests/smoke.py ../video-workspace --render
~~~

macOS 和 Linux 的环境解释器路径是 ../video-workspace/.explainer-studio/venv/bin/python。已在 Windows 测试。若安装中断且技能目录尚未生成，修复依赖后重新执行安装。卸载时移除目标工作区的 .agents/skills/explainer-studio 与本安装器创建的 .explainer-studio，并移除自行添加的 MCP 配置，保留 outputs 中的作品。

## 来源和许可

本仓库由中文科普视频工作区独立整理，保留 [Anything2Explainer 上游许可及署名](skills/explainer-studio/references/UPSTREAM-LICENSE.txt)。上游工具包采用 PolyForm Noncommercial 1.0.0，商业使用请先核对适用范围及授权。Remotion 等第三方组件遵循各自的许可。未为新增代码另行授予开源许可。
