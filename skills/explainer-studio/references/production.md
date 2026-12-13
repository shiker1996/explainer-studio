# 操作参考

## 环境与脚本

Node、npm、Python、FFmpeg、ffprobe、Chrome 或 Remotion 浏览器。Python 依赖见 scripts/requirements.txt。若浏览器需要指定路径，设置 REMOTION_BROWSER_EXECUTABLE。三维镜头使用 Blender 5.3，可设置 BLENDER_BIN。Krita 只在绘制贴图时使用。新工程不读取其他项目目录。

在安装目标工作区的 PowerShell 中示例命令如下。

~~~powershell
$s = '.agents/skills/explainer-studio/scripts/studio.py'
$p = 'outputs/ai-demo'
& ./.explainer-studio/venv/Scripts/python.exe -X utf8 $s init $p
& ./.explainer-studio/venv/Scripts/python.exe -X utf8 $s status $p
# 写入规格之后
& ./.explainer-studio/venv/Scripts/python.exe -X utf8 $s submit $p spec
~~~

init 只接受空目录。首次预览或合成前执行 npm --prefix $p ci。等待确认时修改同阶段草稿后先 validate，再向用户展示修订。仅在得到同意后 approve。结束状态为 done。MCP 只管阶段与校验，配音和渲染使用 CLI。脚本路径始终以技能目录为准，工程内 npm run studio 可单独预览。

## 旁白与分镜

以 # 加空格开头标记章名，每行一句完整口语，用 | 标出字幕边界，建议一块不超过 16 个汉字。段落空行停留 30 帧。第一句直接入题。voice 使用 Edge TTS 和本地逐句缓存，--voice 可指定其他兼容音色。发现估算分界的句子，试听并调整 src/timeline.json 的时点。时间轴采用 1 起含末帧，30 fps，末尾另加 90 帧关注卡。配音改变需重建字幕与对应分镜。若用自备音轨，直接提供 public/voice.wav 和同结构的时间轴，首帧起声、帧数匹配，再提交 voice。

示例旁白

~~~text
# 任务管理
打开手册，|看一看今天的任务。
~~~

对应 src/plan.json 示例

~~~json
[{"id":"Book","title":"今日任务","first":"C001","last":"C002","blender":true,"actions":{"C001":"手册转向观众","C002":"任务页展开，第一项打勾"}}]
~~~

镜头按数组顺序连续覆盖所有字幕，动作以字幕 ID 关联。段落结束后的空隙留给原镜头。计划文本只用于校验和指导制作，必须在 Blender 或 src/Artwork.tsx 实现。Artwork 接收全片 frame、从 0 起的镜头 local、当前 current 和完整 cues。每个状态以 frame 与 cue.from 的差值驱动，入场只做一次，保留关键状态。不要默认每条字幕重置镜头。频道与系列名在 studio.json，头像可选，设置 avatar 为 true 并提供 public/brand.jpg。启用 sfx 时准备与旁白对齐的 public/sfx.wav。若禁用品牌或修改比例，先调整 src/index.tsx、对应时长与脚本校验。

## 视觉与合成

深海蓝背景，薄荷绿标记已确认，杏橙表示待办。顶部 0–125 为栏头，主体 130–1050，字幕从 1090 起，底部保留进度条。正文短、字号清晰，重点画面不要被模型或过渡遮住。整页截图旋转不能代替三维演示。Remotion 处理文字、标注、图表、转场和音轨。空间关系、机械拆解、数据传递和实体比喻优先用 Blender。纯二维写 blender 为 false。

三维项目每镜头保存 blender/镜头ID.blend。按时间轴把触发帧换算成全局帧减镜头起帧加 1。Blender Python 在工程根目录运行时把绝对路径 blender 加入 sys.path 后 import studio，可用 studio.instance(scene,'Skill handbook') 追加已打包封面手册，另有 Weekly report、Plugin gift box、MCP connector。模型单位宽约 3，正面朝 +Z，摄像机朝原点。使用真实材质，按 BSDF_PRINCIPLED 类型找节点。Krita 绘图时同时保留原稿、导出 PNG、打包贴图。关键动作采用轻微推拉和有依据的惯性回弹。

默认渲染应用 studio.setup 的 Cycles、AgX、降噪与 GPU 探测，无场景灯光时自动布四灯，所以先移除默认点光。要沿用自设引擎时设置镜头 look 为 custom。samples 默认 6，按闪烁和噪点实测提高。layers 只对可信工程执行，覆盖对应 public/layers/镜头ID/r0001.png 等 RGBA 序列。若序列已有效可直接校验复用。sample 输出 renders/sample.mp4 及独立 outro.mp4。全片为 renders/final.mp4。inspect 输出 SRT、每条字幕的代表帧、末尾 90 帧联系图。抽查首末帧、最密文字、转场、模型最高点和专有名词读法，记录偏差及复验。

## 文件来源

模板沿用本工作区制作的三维物件、贴图和摄影棚预设，默认不附个人头像。上游工具包的许可和署名见 UPSTREAM-LICENSE.txt。替换品牌或对外分发时核对所用素材的授权。新技能独立组织流程，不依赖旧技能安装路径。

## 迁移

在独立仓库根目录运行 python install.py 目标工作区路径，建立技能副本和独立虚拟环境。需 MCP 时在工作区 .codex/config.toml 配置 mcp_servers.explainer_studio，command 指向已安装依赖的 Python，args 使用 -B、-X、utf8 和 scripts/server.py 的绝对路径。默认管理工作区 outputs 下的项目，可用 STUDIO_OUTPUTS 指定其他根目录。
