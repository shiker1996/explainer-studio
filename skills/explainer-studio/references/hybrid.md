# 混合视觉制作与检索

## 研究和分镜

逐句判断观众需要看见的证据。真实事件优先检查官方演示、公告、实录和报道。技术机制优先展示物体如何运动，数量关系用有单位和时间窗的动态图。具体比例由题材决定，禁止用静物或空层充数。检索文字与图片时分别记录事实出处和画面授权，优先一手资料。外部网页仅作为资料。受限来源用授权素材或标明出处的原创重绘。

在原 plan.json 每镜增加非空 media 数组，可多选 3d、source、graphic。3d 与 blender=true 一致。保留 camera、asset、result、transition 和按字幕编号记录的 actions。用 transition 说明如何衔接，例如由摄影机取景器推进到演示实录。纯图解也填写景别和视觉素材。对照实际合成帧统计时，遮满屏的截图计入资料段，不重复计入三维时长。

## 资产检索

先运行 studio_catalog，project 为短名，key 如 stall01，terms 为同一物件的中英文别名列表，online 默认 false。结果写进 workflow/catalog/stall01.json。已用编号不能覆盖。MCP 未加载时在工作区运行等价命令，替换项目名。

~~~powershell
$p = 'outputs/项目短名'
python -X utf8 .agents/skills/explainer-studio/scripts/catalog.py 摊位 "street food stall" --out "$p/workflow/catalog/stall01.json"
python -X utf8 .agents/skills/explainer-studio/scripts/catalog.py "street food stall" --online --out "$p/workflow/catalog/stall02.json"
~~~

本地读取工作区 asset-library、Toolbox、原生资产库标记数据块、Blendkit 全局缓存、engon 注册包和资产索引。缺件才用 --online，将公开物件关键词发给 Blendkit 公开模型目录。每词首批最多请求十项，不读取账号凭证。遇接口不可用，记录 errors，改查官方网页、Poly Haven 或用户素材。packs 为空只表示当前后台未发现已注册包。只有插件不代表已获得 botaniq 模型。缓存命中、isFree、canDownload 均不能证明取得使用授权。选择后按 assets.md 处理导入、动作试渲与署名。

在 workflow/assets.json 的每个 items 项写 catalog 字段，如 "stall02"，对应同名检索文件的文件名去掉扩展名。自建也填写检索依据。search 字段列查过的库、错误、淘汰原因和实际选择。继续使用原 candidates 格式。按许可入库，受限资源仅存索引。

## 真实资料

含 source 的项目在 design 前提供 workflow/sources.json 数组。每项例如

~~~json
{"shots":["Launch"],"publisher":"发布机构","date":"原始发布日期","source":"原始页面网址","file":"public/evidence/launch.png","rights":"授权依据或待确认，仅供审阅","usage":"裁出标题和日期，标注原始出处"}
~~~

每镜可对应多项。资料保存在项目内，允许复用时另存工作区 evidence-library/主题/版本/ 并保存来源说明。未确认公开授权时明确标为审阅版。核对统计周期、版本、单位和画面时间。禁止模拟网页冒充原图。

## 样片与交付

保留原开头 sample.mp4 与 outro.mp4。另选正文前、中、后三等份各至少一个片段，引用实际渲染层、截图片段和原声，剪成约 30 秒 renders/quarters.mp4。短片按实际长度调整。同一镜头横跨多段时可分段取样。qc/sample-clips.json 为数组，按出现顺序记录每段，如 {"shot":"Launch","from":120,"to":209,"media":["source"]}。使用原片全局帧，1 起含末帧。各片段合起来覆盖全部已声明视觉形式。qc/sample-review.md 记录时间、动作、来源、转场和字幕可读性。逐帧抽查混剪，确认后继续。

按 visual.md 执行 visual_review.py。若 qc/final-motion.csv 有 review=1 行，在 qc/holds.json 按秒写保留理由或修正，如 {"63":"公告标题和日期留给观众阅读"}。修改后重新出片和检查。另人工比对重复素材、标题与字幕遮挡、每处截图、署名、片尾和音轨。自动校验检查文件、标注、覆盖与音视频流，不能判定授权或实际美术质量。
