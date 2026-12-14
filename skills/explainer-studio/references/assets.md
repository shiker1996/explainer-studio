# 三维资产检索与选型

新工程提交 storyboard 后，脚本从三维镜头的 asset 字段生成 workflow/assets.json，缺失时取标题。shots 是分镜快照。items 按实际物件整理，同一资产跨镜合并 shots，一个镜头可对应多件物品。已有清单不覆盖。沿用旧工作流的工程在 design 中记录同样信息。

1. 从镜头距离、轮廓、动作和接触点确定需求。先查工作区 asset-library、模板 Toolbox.blend 和用户指定素材。缺件再用中英文名称及 rigged、animated、FBX、blend 等词检索 Sketchfab、Poly Haven、BlenderKit、CGTrader、GitHub 等。按需选平台。记录查过的来源和未采用原因。
2. 逐项查看作者页、许可证和下载包。明确商用、改编、署名、源文件再分发、团队共享范围。免费或仓库代码开源不自动覆盖模型与贴图。权限不明的候选留作记录，改用可用替代方案。需付费先说明价格与条件。登录由用户操作。
3. 对可用候选用 Blender 禁用自动执行导入，检查比例、轴向、拓扑、近景细节、UV、缺图、骨骼权重、动作片段和关节活动范围。用同一机位、灯光、尺寸渲染代表帧，涉及抓取或行走时加接触与极限姿势。并排查看，比较改造成本、动作质量、风格与渲染时间。网站缩略图不能充当试渲。用户已指定、唯一合适或现成库可用时可只试一个。简单几何或没有合适资产时说明自建理由。
4. 在 items 中记录候选。下例是一项，实际路径以项目为准。kind 可取 library、external、provided、custom。淘汰且未试渲的候选可省 preview，未知信息写明未核实。自建项注明原创和计划，免选型试渲。rights_ok 由制作者根据实际用途填写。校验检查结构、覆盖与试渲图片可读性，许可和动作质量由制作者判断。

~~~json
{
  "name": "龙虾",
  "shots": ["Wake", "Inbox", "Cross"],
  "search": "用户指定 Sketchfab 的 Azazel750 版本，比较过本地简模",
  "choice": "Lowpoly Lobster",
  "reason": "双钳和触须具备独立骨骼，可直接制作近景动作",
  "changes": "替换甲壳材质并给步足、触须和双钳制作动作",
  "candidates": {
    "Lowpoly Lobster": {
      "kind": "provided",
      "source": "https://sketchfab.com/3d-models/lowpoly-lobster-78b367a8d7fc4192ba1d23baca8d8275",
      "author": "Azazel750",
      "license": "CC BY 4.0，附作者、原址、许可链接与修改说明",
      "commercial": "允许署名商用和改编",
      "rights_ok": true,
      "mesh": "FBX，12 个网格",
      "rig": "一套骨架，双钳和步足可控",
      "textures": "原包无贴图，重做材质",
      "animation": "原包无动作",
      "preview": "qc/Wake80.png",
      "review": "双钳比旧版更长，须拉开镜头"
    }
  }
}
~~~

5. 执行 validate 和 submit 的 assets 阶段，无新增审批。选定后把原始文件和工作副本分开，完成材质、绑定修正、动作和灯光适配。按许可将署名写进片尾或发布说明及 renders/credits.md。
6. 处理完成后，将许可允许复用的资产存入工作区 asset-library/英文短名/v编号/。用独立 Collection 收纳模型、骨架和控制器，解除场景位移，打包依赖，标为 Blender 资产。保存 blend、preview.png、credits.md 和使用说明。记录来源、许可、适用动作、修改记录和局限。禁止覆盖旧版本。限制再分发的素材只存允许保存的索引。下次优先搜索库并把需要的集合追加到项目，核对署名和动作。用干净场景回读检查缺失依赖。样片和交付前复核用到的资产与清单一致。
