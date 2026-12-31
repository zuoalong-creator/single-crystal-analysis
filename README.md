# 单晶结构解析与证据核查

**当前版本 v1.1.0** · [更新记录](./CHANGELOG.md) · [按版本下载](https://github.com/zuoalong-creator/single-crystal-analysis/releases)

查看已安装的版本，打开技能目录中的 [VERSION](./VERSION)，或在对话里问 `$single-crystal-analysis 当前使用的是哪个版本？`。反馈问题时请附上这个版本号和相关软件的版本。

面向第一次接触单晶衍射的实验人员，也适合复核已有模型。支持三维电子衍射（MicroED、3D ED、cRED）和单晶 X 射线衍射（SCXRD），适用于小分子、配合物、COF 和 MOF。

**[中文使用说明](./00_单晶解析中文使用说明.md) · [Word 版](./00_单晶解析中文使用说明.docx) · [下载技能包](./single-crystal-analysis.zip) · [送样信息表](./assets/sample-intake.md) · [完整文献索引](./references/method-sources.md)**

## 第一次使用

1. 点上面的“下载技能包”，在 GitHub 文件页点 **Download raw file**。完整解压后，把含有 `SKILL.md` 的 `single-crystal-analysis` 文件夹放到 Windows 的 `%USERPROFILE%\.agents\skills\` 或 macOS、Linux 的 `~/.agents/skills/`。已有同名技能时，先备份到技能目录以外。
2. 打开一个空项目，从技能列表选择“单晶结构解析”。在 Codex CLI 也可以直接输入下面的请求。
3. 按[说明第四节和第十节](./00_单晶解析中文使用说明.md)练习反射、周期连接和粉末峰位检查。运行练习需要 Python 3.10 或以上版本，无需另装 Python 包。

> $single-crystal-analysis 我是第一次做单晶解析。请先问清原料、长晶、制样过程和同批实测 PXRD，再帮我清点现有文件。按“现在能判断什么、还缺哪些证据、下一步做什么”回答。保留原始文件，暂不精修。

只做资料清点时可以先不装晶体学软件。需要从原图提取强度、求解或精修时，按手册第三节选择合适的软件，例如 CrysAlisPro、Olex2 和 SHELX。程序及许可证由使用者另行取得。

> **多轮解析可选用 `/goal`，可能消耗更多 token。** 清点文件、检查一份 CIF 或做一次试算，普通对话就够了。需要逐颗比较模型、反复精修或结合 PXRD 复核时，可以让 Codex 按明确目标连续工作。先限定晶粒数、候选数和停止条件，避免过快用完额度。参见[中文手册第十二节](./00_单晶解析中文使用说明.md)的可复制示例和 [OpenAI 操作说明](https://learn.chatgpt.com/docs/long-running-work?surface=app)。

## 拿到实验数据后

将测试平台的原件单独保存，工作副本按样品、晶粒和扫描分目录。尽量保留原始帧、仪器参数、处理日志，以及同一轮生成的 INS、HKL、RES、CIF 和依赖文件。只有一份 CIF 也能先核对内容。请把[送样信息表](./assets/sample-intake.md)复制到自己的项目中再填写，避免将实验数据放入技能目录或提交到仓库。

| 先说清楚的事 | 为什么要问 |
|---|---|
| 单体和原料的结构图、投料比、金属盐、反离子及添加剂 | 据此提出可能的连接方式和副相，随后用衍射证据检验。 |
| 长晶方法、母液组成、温度、时间、换液、洗涤和保存 | 追踪溶剂可能在哪一步进入或离开晶体。仅凭母液配方无法确定孔内客体。 |
| 如何分散、转到铜网或其他载网、吸液、干燥或冷冻，是否研磨或超声 | 判断制样是否可能改变晶型，并识别载网对元素信号的影响。X 射线实验请改述挑晶、保护和装样过程。 |
| 同批实测粉末 X 射线衍射（PXRD）的原始文件、完整数值谱、波长、取样及测量状态 | 检验所挑晶粒与粉末是否相容。原样、洗涤后和活化后分开记录，模拟谱请注明来源。未测仍可做单晶分析。 |

不清楚的项目可以填“未知”。讨论结果时，请区分**实验直接支持的位点、借助已知片段提出的模型和仍待验证的解释**。几何合理或拟合变好，单独一项都不足以确认新结构。

## 多颗晶体的 3D ED 数据要不要合并

> $single-crystal-analysis 请先按晶胞和制样状态分组，再逐颗比较加入或移除这颗晶体的结果。哪些方向补到了新反射？哪些只是增加重复观测？请把不同晶粒的强度相关性和 CC½ 分开列出，并指出值得补测的方向。

尽量保留每颗晶体的原始帧、角度和追踪记录、还原日志及单独导出的反射文件。只有合并后的 HKL 时，部分问题无法追溯。见 [3D ED 采集、合并与试解前检查](./references/ed-acquisition-merge.md)。指南还说明了如何从 SHELX 日志确认读入的反射数、对称设置和分辨率范围。

## 已经精修了两轮，怎样判断哪一版值得保留

> $single-crystal-analysis 请比较 A、B 两个目录。B 的 R1 降了，但拆了一个基团，也调整过权重。请先列出两轮实际改动，核对反射、局部差峰、化学几何和新增参数。给我保留、回退或暂不能区分的理由。不要修改原件。

尽量给出同轮的 INS、RES、HKL、LST、CIF、FCF 及依赖文件。只有部分资料也能先检查。见[中文说明第十三节](./00_单晶解析中文使用说明.md)、[按异常查找复查步骤](./references/refinement-audit.md)和[可复制的对照表](./assets/refinement-comparison.md)。

如果两轮使用的反射不同，先在共同反射上复查。若数据不足以区分模型，请保留两种解释，并说明补测什么最有帮助。

## 参考文献与方法来源

下表按解析时要做的判断列出文献贡献。[完整文献索引](./references/method-sources.md)区分原文方法、技能中的操作和适用范围。[粉末对照与候选复核指南](./references/pxrd-crosscheck.md)给出具体检查步骤。

| 需要作出的判断 | 参考文献 | 技能如何使用 |
|---|---|---|
| 不同制样状态能否直接比较 | [Sun 等，JACS，2019](https://doi.org/10.1021/jacs.9b04895) · [Xu 等，Nature Communications，2023](https://doi.org/10.1038/s41467-023-39998-x) | 比较温度和客体变化，分开记录晶体生长与测量时的状态。 |
| 追踪晶粒时哪些帧能用于积分 | [Cichocka 等，2018](https://doi.org/10.1107/S1600576718015145) | 将跟踪帧与衍射帧分开，按实际曝光区间核对转角和束位。 |
| 哪些晶粒可以合并 | [Li 等，Nature Communications，2022](https://doi.org/10.1038/s41467-022-31524-9) | 先比较晶格，再检查共同反射的一致性，保留分组前后的统计。 |
| 再加一颗晶体能改善什么 | [Wang 等，2019](https://doi.org/10.1107/S2052252519007681) · [Ge 等，2021](https://doi.org/10.1039/D1FD00020A) · [Xu 等，2018](https://doi.org/10.1016/j.str.2018.02.015) | 逐颗统计新增的独立反射族和重复观测，再核对分壳强度的一致性、局部静电势图和原子位置。 |
| 弱数据能否利用单体结构 | [Sun 等，Angew. Chem. Int. Ed.，2020](https://doi.org/10.1002/anie.202009922) · [Zhou 等，Communications Chemistry，2023](https://doi.org/10.1038/s42004-023-00915-4) | 分别借鉴 COF-300 的直接空间几何约束和 Py-1P 的片段搜索思路。记录先验，检验替代模型。 |
| 构筑单元能否放在这些位置，导出的原子数对吗 | [Mu 等，NextCrystal，CPL，2026](https://doi.org/10.1088/0256-307X/43/10/100802) | [预筛与核查](./references/wyckoff-check.md)借鉴多重性与固定位置不能重复分配的约束，改用于两类构筑单元的中心。另查 CIF 操作全集和占位。四面体节点不套用平面烯键条件。 |
| 如何区分初解和精修 | [Sheldrick，SHELXT，2015](https://doi.org/10.1107/S2053273314026370) · [Sheldrick，SHELXL，2015](https://doi.org/10.1107/S2053229614024218) | 分开报告求解程序、精修引擎、散射模型和限制条件。 |
| 初解中的元素归属可靠吗 | [Zheng 等，CrystalX，JACS，2026](https://doi.org/10.1021/jacs.5c21832) | **可选脚本**　对有序、可信的初解，保留全部峰，逐位[复核非氢元素](./scripts/crystalx_review.py)。保留原解，在相同成分先验、反射集和精修条件下与人工改标结果比较。 |
| 重叠的粉末峰能否分开 | [Cao 等，WPEM，2026 预印本](https://arxiv.org/abs/2602.16372) | **方法借鉴**　用晶胞和波长核对峰位。改变背景和初值后，若各反射的强度分配不稳定，就按峰群报告。拆出的强度不能填入单晶 HKL。 |
| 峰位吻合，峰强为何不符 | [McCusker 等，Rietveld 精修指南，1999](https://doi.org/10.1107/S0021889898009856) | **粉末精修依据**　先查仪器、装样、择优取向和峰形，再检验堆积或客体占位。保留实测谱、计算谱与差值曲线。 |
| 高分候选是否依赖实测谱 | [Yu 等，XRDsol，Nature Communications，2026](https://doi.org/10.1038/s41467-026-70035-9) | **方法借鉴**　保留多个候选并回算粉末谱。技能另加换谱对照，固定晶胞、组成和随机种子，只换输入谱。COF、MOF 用片段搜索，再用三维反射复核。 |
| 何时能讨论绝对构型 | [Klar 等，Nature Chemistry，2023](https://doi.org/10.1038/s41557-023-01186-1) | 先核对是否有支持动力学精修的数据和实际计算记录。单靠运动学拟合不能作此判断。 |
| 如何报告可靠程度 | [Unge 等，Standards for MicroED，2025](https://doi.org/10.1107/S2053229625004875) · [Spek，checkCIF，2020](https://doi.org/10.1107/S2056989019016244) | 结合覆盖度、分辨率、模型质量和验证警报，列明仍未解决的问题。 |

CrystalX 可选用脚本复核元素。NextCrystal 仅借鉴计量约束，未运行其神经网络。第三方程序和权重需另行获取。参与建模或筛选的粉末谱不能再作独立验证。

**结构对照另列。** 例如 [Yi 等的 COF-400](https://doi.org/10.1021/jacs.5c11049) 用于比较堆积，[Nguyen 等的 COF-432](https://doi.org/10.1021/jacs.9b13094) 提供粉末衍射与建模对照。使用文献坐标时，记录对应的补充材料、CIF 数据块或存档号，以及做过的变换。

**论文写作时按实际工作引用。** 借鉴搜索思路不代表运行过遗传算法或模拟退火。报告中分别写清使用的程序及版本、采用的结构先验和实际执行的验证。完整索引还将拓扑、计算方法、扩展阅读与软件资料分开列出。

## 分裂提示和判别反射

> $single-crystal-analysis 请核对同轮 LST 和 RES。分裂提示是否集中在共用位移参数的原子上？两个候选在哪些反射上的预测差别最大？请单列两者都解释不好的反射。

参见[中文说明第十四节](./00_单晶解析中文使用说明.md)和[工具示例](./references/model-diagnostics.md)。有 4D-STEM 时可另外核对取向、叠晶、剂量与倾转记录。包内没有扫描重建程序。

## 复核工具

- [refinement_audit.py](./scripts/refinement_audit.py) 比较两份化学式乘 Z 后的每胞元素数，也能筛查简单 DFIX 中的重复距离。用 `python -B scripts/test_refinement_audit.py` 自检。
- [fcf_overlap.py](./scripts/fcf_overlap.py) 核对两份同设置、单畴合并的 SHELXL LIST 4 输出。仅比较索引、状态和打印值，不给模型排名。见[适用条件与命令](./references/refinement-audit.md)。用 `python -B scripts/test_fcf_overlap.py` 自检，未安装 Gemmi 时跳过。
- [ed_shells.py](./scripts/ed_shells.py) 对整理好的反射表按分辨率分组，比较工作集和留出测试集。练习数据的工作集 R_amp 为 0，测试集为 0.5，可观察拟合和独立检验的区别。
- [periodic_graph.py](./scripts/periodic_graph.py) 检查给定周期连边的连通维数和子格指数。连接关系要先由使用者核实，脚本不会自动命名拓扑或判定穿插。
- [pxrd_check.py](./scripts/pxrd_check.py) 用波长和候选晶面间距对照已提取的粉末峰位。列出歧义、未匹配、超出范围及不可达项，不做自动寻峰、全谱精修或定量物相分析。参见[演练与输出解释](./references/pxrd-crosscheck.md)。
- 两条粉末曲线可运行 `python -B scripts/pxrd_check.py A.csv B.csv --profiles` 查重复缩放。另有[可选 CrystalX 复核](./references/pxrd-crosscheck.md#可选的-crystalx-复核步骤)，需另装依赖和权重。它只建议元素归属，不自动精修。

- [位置预筛与 CIF 计量核查](./references/wyckoff-check.md)可用 `python -B scripts/wyckoff_check.py plan --group 88 --counts 4 8` 试算。`cif` 模式需 Gemmi。另运行 `python -B scripts/test_wyckoff.py` 做 10 项专项测试，缺 Gemmi 时跳过其中 5 项。
- 在包含 [SKILL.md](./SKILL.md) 的目录运行 `python -B scripts/self_test.py` 可执行 11 项自检。自检只验证工具在模拟输入上的行为。请参阅[弱 ED 求解流程](./references/weak-microed-cof-solving.md)和[证据核查说明](./references/ed-evidence.md)了解真实样品的判断依据。
