# 单晶解析方法与文献索引

按问题选读。给样品写方法时，请只列实际使用的程序、实验和先验。引用某一算法的思路不等于运行了该算法。分壳复核、同族留出、不同原始数据处理的对照以及配套脚本的实现属于本技能的分析做法，不能归为某一篇文章的原始流程。

## 反射判别和空间分辨衍射

[异常位点与判别反射](model-diagnostics.md)中的参数分组、反射族分组规则和阈值敏感性检查是本技能的实现。下列论文提供方法背景。

| 公开资料 | 适用范围 |
|---|---|
| [Sheldrick，2015，Crystal structure refinement with SHELXL](https://doi.org/10.1107/S2053229614024218) | 理解精修模型、无序及约束。位点提示仍需核对最终日志、差图和化学几何。 |
| [Ophus 等，2022，Automated Crystal Orientation Mapping in py4DSTEM](https://doi.org/10.1017/S1431927622000101) | 用扫描衍射和候选模板判别取向，检查多晶粒叠加与匹配歧义。 |
| [Gholam 等，2026，A 4D-STEM Tomographic Framework Assisted by Object Tracking for Nanoparticle Structure Determination](https://doi.org/10.1002/smtd.71095) | 用倾转序列跟踪和分割纳米颗粒，提取逐粒 3D ED。材料、剂量和步长需重新评估。 |

## 精修复查与方法依据

[精修复查指南](refinement-audit.md)按异常现象列出检查步骤。[对照表](../assets/refinement-comparison.md)用于记录两轮精修的输入、模型改动和判断依据。模拟练习只检验工具在给定输入下的行为，不能据此估计真实样品的解析成功率。

| 复查问题 | 可查的正式资料 | 本技能采用的做法 |
|---|---|---|
| 晶畴和重叠 | M. Sevvana 等，Acta Cryst. D 2019，[Non-merohedral twinning: from minerals to proteins](https://doi.org/10.1107/S2059798319010179) | 区分分畴积分与事后构造的候选文件，核对重叠和 HKLF 来源。 |
| 孔内散射 | A. L. Spek，Acta Cryst. C 2015，[PLATON SQUEEZE](https://doi.org/10.1107/S2053229614024929) 和 [2020 年 checkCIF 说明，第 4.2 节](https://journals.iucr.org/e/issues/2020/01/00/su5533/) | 核对低角数据、主体、空腔、积分基准与实际采用的外部贡献。X 射线积分只用来核对数量级。 |
| 无序、限制及实际指令 | G. M. Sheldrick，[SHELXL 精修](https://doi.org/10.1107/S2053229614024218) 及 [SHELX 文档](https://shelx.uni-goettingen.de/) | 比较最简单可行模型，复查氢、自由度、限制和最后一轮文件。脚本做有限文本检查，实际语法以所用版本手册为准。 |
| 报告字段与反射 | IUCr coreCIF 的[透射率下限](https://it.iucr.org/Gb/ch4o2v0001/Iexptl_absorpt.correction_t_min.html)及[反射状态](https://it.iucr.org/Gb/ch4o2v0001/Irefln.include_status.html) | 区分透射率与比值，查原始测量及程序的实际导出约定。不能从单个状态码重建精修子集。 |

本技能规定了逐项回退的顺序，并提供对照表和脚本。下文按主题列出论文与程序文档。具体指令以所用版本的文档为准，运行情况以日志为准。

## PXRD 对照、候选生成与位点复核

下表将论文方法和技能增加的检查分开列出。具体操作见[粉末对照与候选复核](pxrd-crosscheck.md)。三种第三方程序、模型权重及数据库均需另行获取。

| 文献和查阅位置 | 原文方法 | 对单晶解析技能的贡献 | 适用边界 |
|---|---|---|---|
| B. Cao 等，2026，[AI-Driven Structure Refinement of X-ray Diffraction](https://arxiv.org/abs/2602.16372)，[预印本 v2 图 1–2](https://arxiv.org/html/2602.16372v2) | WPEM 用晶胞和波长约束峰位，通过期望最大化算法在全谱中分配重叠反射的贡献。 | **方法借鉴。** 比较不同背景、初值和候选相组合下的残差与峰群总强度。分峰结果不稳定时，按峰群报告。调胞后还要逐晶粒检查 ED 反射。 | [峰位脚本](../scripts/pxrd_check.py)可核对给定峰位和排查重复曲线，未实现 WPEM。拆峰值不能补入单晶 HKL。区分轮廓分解、调胞及坐标精修，注明 Rwp 取点规则。另见[程序说明](https://pypi.org/project/PyXplore/2026.10.16/)与[中文手册](https://bincao.work/PyWPEM/manual_zh.html)。 |
| K. Zheng 等，JACS 148，20412–20421（2026），[CrystalX: High-Accuracy Crystal Structure Analysis Using Deep Learning](https://doi.org/10.1021/jacs.5c21832)，[作者公开稿第 6、10、12–13 页](https://arxiv.org/pdf/2410.13713v2)及[程序说明](https://github.com/InternScience/CrystalX) | CrystalX 对单晶 X 射线初解分别预测非氢元素类型与所连氢原子数。 | **可选脚本。** [全峰复核](../scripts/crystalx_review.py)保留可信初解的全部峰，只输出非氢元素建议。优先检查低置信度或被强制改标的位点。每次只改一处，用相同先验、反射和精修条件对比原解与人工方案，并检查键长及位移参数。 | 适用于峰位可靠的有序片段，不能代替定相或无序建模。挂氢数预测不能定位氢原子。论文的 X 射线结果不能外推为 ED 成功率。 |
| D. Yu、Z. Zhu、F. Leng、Y. Zhu，Nature Communications 17，3274（2026），[Equivariant diffusion solution for inorganic crystal structure determination from powder X-ray diffraction data](https://doi.org/10.1038/s41467-026-70035-9)，[原文 Methods 与图 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC13066618/)，[论文代码存档](https://doi.org/10.5281/zenodo.17837824) | XRDsol 用粉末谱、已知晶格和原胞计量引导扩散模型生成多组无机晶体坐标，再回算粉末谱排序。 | **方法借鉴。** 保留次选并检查多余峰、缺峰和短接触。技能另设换谱对照，固定晶胞、组成和随机种子，只换输入谱。若仍高分，应评估已知晶胞和组成对结果的影响。 | 实测基准 ICDD-20 为原胞不超过 20 个原子的无机物。复杂 COF、MOF 改用[片段搜索](weak-microed-cof-solving.md)，再逐晶粒复核三维反射。建模用谱不能再作独立验证。 |

粉末精修另参考 L. B. McCusker 等，J. Appl. Cryst. 32，36–50（1999），[Rietveld refinement guidelines](https://doi.org/10.1107/S0021889898009856)。当峰位吻合而强度有偏差时，先查仪器、装样、背景、峰形和择优取向，保留实测、计算和差值曲线，再判断是否需要修改结构模型。

## 构筑单元位置与每胞计量

Mu、He、Zhu、Yin，Chinese Physics Letters 43，100802（2026），[NextCrystal: A Symmetry-Driven Generative Framework for Crystal Structure Prediction](https://doi.org/10.1088/0256-307X/43/10/100802)，见[正式版式 (3) 与表 2](https://cpl.iphy.ac.cn/en/article/pdf/preview/10.1088/0256-307X/43/10/100802.pdf)和[作者代码](https://github.com/Mu-Jinming/NextCrystal/tree/773549e0fc64c2b7ff161e4b38de82cbcc5b9c06)。原文按元素计量约束 Wyckoff 分配，固定轨道不可重复使用。表 2 衡量给定组成后的结构匹配率，不能推算弱 ED 的定相率。

**采用范围。** [自编工具](../scripts/wyckoff_check.py)把计数改用于两类有序满占构筑单元的中心。单取向共面烯键的几何限制、显式操作和 CIF 占位核查均由本技能另加。使用 COF‑300 和 COF‑400 的公开坐标作[对照](wyckoff-check.md)。未运行 NextCrystal 神经网络。发现冲突后须核对晶胞、原点、无序模型和精修记录。

## 样品状态、数据还原和结构求解

| 文献 | 可借鉴的步骤和局限 |
|---|---|
| T. Sun 等，JACS 2019，[Atomic-Level Characterization of Dynamics of a 3D Covalent Organic Framework by Cryo-Electron Diffraction Tomography](https://doi.org/10.1021/jacs.9b04895) | COF-300 的不同状态及 cryo-EDT。取用 SI 的 CIF 时，核对具体晶型、客体与温度，常温和低温条目分开。 |
| S. Ito 等，CrystEngComm 2021，[Structure determination of small molecule compounds by an electron diffractometer for 3D ED/MicroED](https://doi.org/10.1039/D1CE01172C) | 专用电子衍射仪的小分子采集与还原实例。具体命令、格式兼容性以安装版本为准。 |
| J. Li 等，Nature Communications 2022，[Atomic-resolution structures from polycrystalline covalent organic frameworks with enhanced cryo-cRED](https://doi.org/10.1038/s41467-022-31524-9) | 对照制样及客体状态。先按晶格聚类，再按反射一致性筛选合并组。使用该原则不能声称自己做了低温采集或层次聚类。 |
| Y. Xu 等，Nature Communications 2023，[Symmetry-breaking dynamics in a tautomeric 3D covalent organic framework](https://doi.org/10.1038/s41467-023-39998-x) | 客体移除、水合与对称性变化的实例。比较生长、换液、干燥和真空后的样品状态。不可据类比确定未知样品的互变异构。 |
| T. Sun 等，Angewandte Chemie International Edition 2020，[Direct-Space Structure Determination of Covalent Organic Frameworks from 3D Electron Diffraction Data](https://doi.org/10.1002/anie.202009922) | 对 COF-300 用几何约束与遗传算法做直接空间求解。已知体系截断到约 3.78 Å 的案例不构成普适最低分辨率。 |
| G. Zhou、T. Yang、Z. Huang，Communications Chemistry 2023，[Structure determination of a low-crystallinity covalent organic framework by three-dimensional electron diffraction](https://doi.org/10.1038/s42004-023-00915-4) | 低结晶度 Py-1P 的 3DED 与模拟退火，比较直接法、双空间和电荷翻转。可借鉴片段降维及几何复核。 |
| J. Unge 等，Acta Crystallographica C 2025，[Standards for MicroED](https://doi.org/10.1107/S2053229625004875) | 结合分辨率、覆盖、统计与模型质量评价 MicroED。结合样品及数据质量解释限制。 |

## 3D ED 的采集、聚类和结构比较

以下论文和程序文档可用于核对[采集与合并步骤](ed-acquisition-merge.md)。请根据本次采集日志、程序版本和原始反射选择过滤条件，并保留筛选前后的统计结果。

| 资料 | 采用的判断及边界 |
|---|---|
| Cichocka 等，J. Appl. Cryst. 2018，[High-throughput continuous rotation electron diffraction data acquisition via software automation](https://doi.org/10.1107/S1600576718015145) | §5.1 讨论离焦跟踪、时间与束位。先核对采集方案是否插入跟踪帧，不假定所有仪器采用同一做法。 |
| Martynowycz 等，PNAS 2021，[Benchmarking the ideal sample thickness in cryo-EM](https://doi.org/10.1073/pnas.2108884118) | 蛋白酶 K 薄片和不同电压的比较，说明需看实验条件。不能据此给所有 MOF 或 COF 设固定厚度上限。 |
| Wang、Zou 与 Smeets，IUCrJ 2019，[Automated serial rotation electron diffraction combined with cluster analysis](https://doi.org/10.1107/S2052252519007681) | 先按晶格缩小范围，再查共同反射的强度一致性。对分辨率、强度筛选和聚类切点做敏感性检查。 |
| Wang 等，J. Appl. Cryst. 2018，[On the quality of the continuous rotation electron diffraction data for accurate atomic structure determination of inorganic compounds](https://doi.org/10.1107/S1600576718007604) | 表 2 中 ZSM-5 使用相同参考晶胞和分辨率。区分拟合残差与坐标偏差，不能把个案的 R1 当新结构验收线。 |
| Ge 等，Faraday Discuss. 2021，[On the completeness of three-dimensional electron diffraction data for structural analysis of metal–organic frameworks](https://doi.org/10.1039/D1FD00020A) | 表 2、4 与图 3–5。分开评估新增覆盖、强度相关性、局部静电势图和坐标。参考模型若含被评估的反射，坐标偏差属于内部比较。 |
| Xu 等，Structure 2018，[A Rare Lysozyme Crystal Form Solved Using Highly Redundant Multiple Electron Diffraction Datasets from Micron-Sized Crystals](https://doi.org/10.1016/j.str.2018.02.015) | 高冗余溶菌酶案例只作比较方法参考。完整度、信噪和重复度可同时变化。 |
| Sheldrick，[SHELX-97 手册](https://www.tsurumi.yokohama-cu.ac.jp/xtal/members/shelx/shelx.pdf)及 [SHELX 官网](https://shelx.uni-goettingen.de/) | 核对 LATT/SYMM 与标准 HKLF 4 列宽。不同求解器的指令和实读范围另核对所用版本与 LST。 |

动力学绝对构型检验另见下文 Klar 等（2023）。

## 精修、验证和计算方法

| 文献 | 适用边界 |
|---|---|
| G. M. Sheldrick，Acta Cryst. A 2008，[A short history of SHELX](https://doi.org/10.1107/S0108767307043930) 和 2015，[SHELXT – Integrated space-group and crystal-structure determination](https://doi.org/10.1107/S2053273314026370) | SHELXS/D 的方法背景及 SHELXT 的双空间求解。检查实际定相所用的散射模型和数据。 |
| L. Palatinus、G. Chapuis，J. Appl. Cryst. 2007，[SUPERFLIP](https://doi.org/10.1107/S0021889807029238) | 电荷翻转求解，须另核查密度图和周期片段。 |
| G. M. Sheldrick，Acta Cryst. C 2015，[Crystal structure refinement with SHELXL](https://doi.org/10.1107/S2053229614024218) | 精修、限制与外部结构因子贡献。使用 ABIN 接口不代表执行了 SQUEEZE，孔散射项也不能单独确定客体。 |
| O. V. Dolomanov 等，J. Appl. Cryst. 2009，[OLEX2](https://doi.org/10.1107/S0021889808042726) 和 L. J. Bourhis 等，Acta Cryst. A 2015，[Olex2 dissected](https://doi.org/10.1107/S2053273314022207) | 区分 Olex2 界面、olex2.refine 引擎与外部 SHELXL。 |
| A. L. Spek，Acta Cryst. E 2020，[checkCIF validation ALERTS: what they mean and how to respond](https://doi.org/10.1107/S2056989019016244) | 警报追因、复检与回应。 |
| A. Cleverley、R. Beanland，IUCrJ 2023，[Modelling fine-sliced three dimensional electron diffraction data with dynamical Bloch-wave simulations](https://doi.org/10.1107/S2052252522011290) | 连续旋转、精细角度采样与多束强度模拟。 |
| B. Mendis，Acta Cryst. A 2024，[Modelling dynamical 3D electron diffraction intensities. I. A scattering cluster algorithm](https://doi.org/10.1107/S2053273323010689) | 查阅多束方程与算法区别。自行对角化 Bloch 矩阵不等于实现文中的散射簇算法。 |
| B. Colmey 等，Acta Cryst. A 2026，[The role of absorption in 3D electron diffraction dynamical structure refinement](https://doi.org/10.1107/S2053273326009459) | 解释忽略吸收的局限。引用讨论不代表实际做了吸收校正。 |
| P. B. Klar 等，Nature Chemistry 2023，[Accurate structure models and absolute configuration determination using dynamical effects in continuous-rotation 3D electron diffraction data](https://doi.org/10.1038/s41557-023-01186-1) | 具备适当数据时的动力学精修和绝对构型检验。运动学 R 值或空间群标签无法替代。 |
| L. Zoubritzky、F.-X. Coudert，SciPost Chemistry 2022，[CrystalNets.jl: Identification of Crystal Topologies](https://doi.org/10.21468/SciPostChem.1.2.005) | 周期图与拓扑识别。应另列所用[拓扑档案](https://github.com/Liozou/CrystalNetsArchive/releases/tag/V3)及版本。自带脚本只算连通维数和子格指数。 |

## 结构对照与化学类比

这些论文用于核对已知结构、几何或排查不合适的模板。取用坐标时另列 SI 表号、CIF 数据块或存档号、获得方式和具体变换。没有取得坐标时说明只参考了文字或图。

| 文献 | 可查内容 |
|---|---|
| L. Yi 等，JACS 2025，[Moiré Patterns of Two-Dimensional Covalent Organic Framework Single Crystals Created by Superstacking](https://doi.org/10.1021/jacs.5c11049) | COF-400 堆积与不同状态的结构。对照 SI 各表、空间群设置及 CCDC 存档，勿由样品标签推断堆积。 |
| H. L. Nguyen 等，JACS 2020，[A Porous Covalent Organic Framework with Voided Square Grid Topology for Atmospheric Water Harvesting](https://doi.org/10.1021/jacs.9b13094) | COF-432 的二维 mtf 模型。粉末衍射与计算建模来源，不能当作新样品单晶实测坐标。 |
| H. L. Nguyen 等，JACS 2020，[3D Covalent Organic Frameworks Selectively Crystallized through Conformational Design](https://doi.org/10.1021/jacs.0c11064) | COF-790 的 fjh 对照。相同节点度数仍可能有不同连接臂和晶胞。 |
| Y. Lan 等，Nature Communications 2018，[Materials genomics methods for high-throughput construction of COFs and targeted synthesis](https://doi.org/10.1038/s41467-018-07720-x) | ffc 网络与构筑单元。超胞必须有独立衍射支持。 |
| J. Sun 等，Angewandte Chemie International Edition 2002，[QMOF-1 and QMOF-2](https://pubmed.ncbi.nlm.nih.gov/12458509/) 和 Y. Wu 等，J. Coord. Chem. 2009，[Microporous 3-D chiral metal-organic framework with a quartzlike topology based on an achiral building unit](https://doi.org/10.1080/00958970902902713) | 异烟酸锌石英型网络及不同结构描述。分开验证金属、周期连接、绝对结构与水合数。 |
| V. Rep Kaulić 等，Croatica Chemica Acta 95，[Transition Metal-Mediated Hydrolysis of the Imine Bond in 2-Azomethine Benzothiazoles](https://doi.org/10.5562/cca3907) | 表 1 可作邻羟基席夫碱几何类比。受限键长不能反过来证明质子位置。 |

另有 S. J. Lyle 的 [UC Berkeley 博士论文](https://escholarship.org/uc/item/8pt9n281)（2019，第 4 章），可追溯早期结构假说。学位论文与后续发表的模型应分别注明证据等级。

## 选读与软件资料

- [COF+](https://doi.org/10.1021/jacs.4c12757) 结合化学先验与粒子群优化。实际运行前查适用域、限制和版本，保留常规对照。只读过文献时不写成采用过该程序。
- 官方资料包括 [CrysAlisPro 合并](https://rigaku.com/products/crystallography/learning/cap-tip010)、[弱 ED 分辨率](https://rigaku.com/products/crystallography/learning/cap-tip020)、[Olex2 电子散射](https://www.olexsys.org/olex2/docs/tasks/refining-ed-structures/)、[SHELX](https://shelx.uni-goettingen.de/)、[checkCIF](https://checkcif.iucr.org/) 及 [CCDC](https://www.ccdc.cam.ac.uk/deposit/upload)。另见 Oxford Instruments 关于 [TEM 载网对 EDS 信号影响](https://nano.oxinst.com/library/past-blogss/tem-tips-and-tricks-sample-geometry) 的技术说明。此类资料与期刊论文分列。
