# 构筑单元位置预筛与 CIF 计量核查

这两项核查可以分开使用。开始建模前，用 `plan` 检查两个构筑单元的中心能否按给定数目安排。拿到 CIF 后，用 `cif` 检查原子展开后的数量。前者按**中心**计数，后者按**原子**计数。两者都不读取衍射强度，不自动修改结构。

在包含 `SKILL.md` 的目录运行以下命令。使用 Python 3.10 或更高版本。Windows 可把 `python` 换成 `py -3`。先保留原始文件，记录命令、版本、假设、JSON 输出和处理决定。

## 1. 先写清晶胞和构筑单元

1. 从逐晶粒索引与消光提出候选空间群，先统一常规晶胞、轴序和原点。注明每胞化学式单元数 Z、连接方式、互穿数和溶剂假设。不能把最简式下标、原胞数、独立原子数或投料比直接当作每个常规胞中的中心数。
2. 每种构筑单元取一个在自身对称操作下定义一致的中心，例如四面体中心碳或唯一中央双键的中点。确认两类中心各自化学等价、有序、满占且不共享同一位置。多种互变体、空间无序、缺陷、部分占位或中心数未定时，分假设试算，保留平均结构和低对称备选。
3. 一个中心按空间群操作生成一组等价位置，称为一条轨道。其位置数为多重性。数目必须由多重性相加得到。无自由坐标的轨道在两类中心之间总计最多使用一次。有自由坐标的同一字母可重复，但还要用实际坐标核实不同轨道没有重合、退化或碰撞。

```powershell
python -B scripts/wyckoff_check.py plan --group 88 --counts 4 8
python -B scripts/wyckoff_check.py plan --group 88 --counts 4 8 --assign a c
python -B scripts/wyckoff_check.py plan --group 88 --counts 4 8 --assign a ab
```

- 支持常规胞空间群号 70、82、88、98、122、141。只接受两类中心，每类 1–512 个。按输入顺序分别计数。其他空间群要查相应设置的 Wyckoff 表，不取相近群替代。
- 第一个例子得到 6 种字母组合。`letter_multisets` 不代表不同结构的数目。`example_only` 仅为一种可行示例，未排序，也未求坐标。`--assign` 用两个小写字母串指定已有方案。第二例为 4a 与 8c。第三例中第二类用了 4a 和 4b，与第一类的 4a 冲突。
- `count_possible` 仅说明计数可行。`assignment_conflict` 只指给定分配有冲突，检查 `assignment_conflicts` 中的多重性和、固定轨道复用或四重反轴限制。同群其他方案可能仍成立。`conflict_under_assumptions` 表示当前假设下没有分配，须回查晶胞、计量、占位与无序，不能据此删除整个空间群。

### 何时才能加平面条件

仅当**第一类**有唯一中央 C=C，双键与直接连接的四个碳共面，且该片段只有一个有序取向时，才比较以下两次结果。保留未加条件的结果。

```powershell
python -B scripts/wyckoff_check.py plan --group 88 --counts 4 8
python -B scripts/wyckoff_check.py plan --group 88 --counts 4 8 --planar-first
```

第二次为零。四重反轴（−4）若保持这个平面不变，将把面内唯一的双键方向转到垂直方向，无法保持单取向。此选项只检查第一类中心是否落在含 −4 的位置，不检查其他局部对称操作。**四面体中心、不同取向共存或核心几何未知时请关闭。** 不能用芳环大致平坦代替此条件。即使有分配，也要检查中心周围连接臂能否按位点对称性互换，再查周期连通性、接触、逐晶粒反射和同批 PXRD。

## 2. 在使用 CIF 回算前核账

```powershell
python -m pip install gemmi==0.7.5
python -B scripts/wyckoff_check.py cif "样品.cif"
python -B scripts/wyckoff_check.py cif "多块.cif" --block sample
```

第三行用于选择 `data_sample`。此模式独立于上面的六群表，适用于 Gemmi 能识别操作集合的常规小分子 CIF。需要完整的显式操作列表（含中心化），以及同一张表中的原子标签、元素符号、分数坐标和占位。仅有空间群名、无显式操作的 CIF 也可能合法，本工具会要求复核。遇到报错先检查编码、数据块、数值缺失和列名，不能默认缺失占位为 1。

1. 先核对操作全集与声明的群号、符号和原点。`operations` 为所列条目数，`reference_order` 为声明群号对应参考设置的操作数，非标准胞要另行确认。操作缺失、冲突或设置不明时，不用残缺列表推算整胞。对照原始导出、精修文件的 LATT、SYMM 和日志确认原点、轴序与中心化，保留原件后再单独导出复核。
2. 对每个独立原子求保持它不动的操作数，按操作总数除以该值求多重性 m，再分元素累计 m × CIF 占位。`special_sites` 列出特殊位置，`partial_sites` 统计非满占行。SHELX 的 SOF 可能含特殊位置权重和自由变量编码，不能原样填入 CIF 占位。脚本不解析 RES 或自动换算 SOF。
3. `atom_totals` 与简单元素总式 `_chemical_formula_sum` 乘 `_cell_formula_units_Z` 比较。`differences` 为展开数减声明数，列出每胞绝对差超过 0.02 个原子的元素。复杂括号式、带电符号或不明 Z 须人工核实。缺氢、未列溶剂、掩膜、无序组和舍入都可能产生差值，不要用补客体或调占位凑平。
4. 分数坐标按各分量与最近整数的偏差判等，最大偏差 ≤10⁻⁷ 视为重合，介于 10⁻⁷ 与 10⁻⁴ 的近特殊位置提示复核。轨道按小数点后七位去重，精度不稳时停止或提示。`coincident_orbits` 提醒检查重复导出或合理混占。对接近重合的位点须另查实际距离和不确定度。脚本不移动坐标。
5. `review` 先查 `notes`，缺数或冲突不等同于结构错误。`counts_agree_only` 仅限此处的计量一致，漏掉的等量错误、元素错配、键网问题和系统消光仍需另查。正常给出 JSON 时退出码为 0，包括待复核结果。输入无法解析时退出码为 2。批处理必须读取 `status`。

## 3. 复验与出处

```powershell
python -B scripts/test_wyckoff.py
```

5 项计数测试使用标准库，另 5 项 CIF 测试需要 Gemmi。若显示 `skipped`，请勿报告 10 项全通过。原有 `scripts/self_test.py` 单独运行。

- [Mu 等，NextCrystal，Chinese Physics Letters 43, 100802 (2026)](https://doi.org/10.1088/0256-307X/43/10/100802) 的式 (3) 约束元素计数和固定位置复用。参照[作者的 Wyckoff 表](https://github.com/Mu-Jinming/NextCrystal/blob/773549e0fc64c2b7ff161e4b38de82cbcc5b9c06/data/wyckoff_template.json)。本脚本在六个群中独立计算两类中心的组合，增加条件式片段判断及 CIF 检查。没有运行其生成模型，也未包含模型权重。
- [IUCr 对位置多重性的定义](https://www.iucr.org/__data/iucr/cifdic_html/3/CORE_DIC/Iatom_site.site_symmetry_multiplicity.html)用于解释等价位置计数。CIF 复核使用 [Gemmi](https://gemmi.readthedocs.io/en/latest/symmetry.html)。
- [Sun 等，COF‑300](https://doi.org/10.1021/jacs.9b04895) 的 5 份 CIF（SI 002–006）用于检查四面体中心和整胞计量。4a 与 8c、4b 与 8d 均可保留。[Yi 等，COF‑400](https://doi.org/10.1021/jacs.5c11049) 的 3 组坐标（表 S9、S11、S14）按 Fddd 原点选择 2 检查满占非氢骨架，均得每胞 C368 N32 O32。两组资料来自两个结构体系，不能当作八种独立未知材料的求解试验。

