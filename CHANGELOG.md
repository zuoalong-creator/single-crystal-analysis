# 单晶解析 Skill 更新记录

在本机打开 [VERSION](VERSION) 查看已安装的版本。在 [GitHub Releases](https://github.com/zuoalong-creator/single-crystal-analysis/releases) 按标签查找对应的说明和下载包。版本号依次表示主版本、次版本和修订号，分别用于不兼容变更、兼容的新功能及修复或文档更正。

## v1.1.0 · 2026-12-31

- 新增 [分裂提示检查](scripts/split_audit.py)，对照 SHELXL 日志和位移参数，提示可能由共享参数引起的成组警告。
- 新增 [判别反射检查](scripts/reflection_contrast.py)，用候选预测划分反射族、定标并比较残差。增加缺测、理论零和合成案例测试。
- 补充[无序、孪晶与 4D-STEM 复查方法](references/model-diagnostics.md)。中文手册第十四节说明怎样准备输入和运行自检。

## v1.0.0 · 2026-12-27

这是首个带版本号的发布版。此前的版本未编号，复核旧项目时请保留当时的安装包或提交编号。

- 技能入口和两版中文手册标明版本。解析报告会分别记录技能与实际使用的软件版本。
- 整理了[方法与文献索引](references/method-sources.md)，列出公开论文、程序文档和各项检查的适用条件。
- 本版包含[多晶粒 3D ED 合并检查](references/ed-acquisition-merge.md)、[单晶与 PXRD 对照](references/pxrd-crosscheck.md)和[两轮精修复查](references/refinement-audit.md)。沿用已有计算脚本和判断标准。
