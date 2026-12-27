# MSE-Land 研究资料核对清单

- 核对日期：2026-12-27
- 核对原则：只记录已从出版页、机构开放库或论文全文实际确认的信息；未核实的部分明确标注，不凭标题推断方程或结论。
- 核对方式：出版页/DOI 元数据 + 开放获取 PDF 全文提取（HAL、Copernicus GMD、Utah State University、Inria HAL、Wiley 开放获取页、GFZ/AGU 出版页）。
- 与本设计的关系：见 [phase-0-architecture.md](../design/phase-0-architecture.md) 与 [ADR-0001](../decisions/ADR-0001-technology-choice.md)。

## 核验状态说明

| 标记 | 含义 |
|---|---|
| `全文已核对` | 已取得开放 PDF 并定位到具体章节/方程 |
| `出版页已核对` | 已核对 DOI、书目、摘要与出版页可见正文，但未取得完整 PDF |
| `摘要/元数据已核对` | 已核对出版页与机构库元数据及摘要，未核对方程细节 |

## 1. Issue #1 列出的 7 篇核心参考

### [R1] Schott et al. (2024) — Terrain Amplification using Multi-scale Erosion
- **书目**：Hugo Schott, Eric Galin, Eric Guérin, Axel Paris, Adrien Peytavie. *ACM Transactions on Graphics*, 43(4), pp. 1–12, July 2024. DOI: [10.1145/3658200](https://doi.org/10.1145/3658200)
- **开放全文**：[HAL hal-04565030v1](https://hal.science/hal-04565030v1/file/2024-MultiScaleHydro-Author.pdf)；开源实现：[github.com/H-Schott/MultiScaleErosion](https://github.com/H-Schott/MultiScaleErosion)
- **状态**：`全文已核对`（§4.1–4.4、§5、§6）
- **具体支持的结论**：
  - §4.1 Eq. (1)–(2)：MFD 流量权重 `w(p,q) = s^p / Σ s^p`，实验取 `p = 1.3`（引 Holmgren 1994），汇流面积按上坡邻域加权迭代；每轮侵蚀后可复用上一轮流路近似以减少路由次数。
  - §4.2 Eq. (3)–(5)：标准 stream power `∂h/∂t = u - k s^n a^m`，`m/n = 0.5`；放大场景下忽略抬升项，采用带 `s_max, a_max` 钳位的迭代式 `h^{i+1} = h^i - k ė`，避免陡坡过深切入；硬度函数 `ρ(p) ∈ [0,1]` 给出 `k(p) = k(1-ρ(p))`。
  - §4.3：热稳定（热侵蚀）以临界坡角 `γ_0`（`s_0 = tan γ_0`）约束，平行迭代式 `h^{i+1}(p) = h^i(p) + k_γ(α^i(p) - β^i(p))`，`s_0(p)` 可空间扰动。
  - §4.4：悬浮泥沙 `g^{i+1} = c^i + t^i - d^i`，`h^{i+1} = h^i + d^i`；产沙 `c^i = k_c e^i`，输沙用与汇流相同的权重 `w`，沉积由 `φ = t - e` 决定。
  - §5.1–5.2：扩散式高程重定标高（保护峰、脊线、鞍部）+ 多尺度 breaching（受 Barnes et al. 2014 启发，逐级减小开挖半径，最终一步 `r_n = 1` 保证水文一致性并避免一格宽沟）。
  - §6：报告在 Intel Core i7 4 GHz / 16 GB RAM / NVIDIA GTX 3080 上完成 `256² → 8192²`（×32）放大。**注意**：这是论文中的硬件与结果，不是本项目实测数据。
- **假设与局限**：以视觉放大与可控性为目标，非地质时间尺度的严格质量守恒模拟；沉积模块为"产生-输运-沉积"模型且显式不重复计算基岩剥蚀（§4.4）。
- **本项目采用**：Phase 3 多尺度放大基线（重定标高 + 多尺度 breaching）；Phase 1 MFD `p = 1.3` 与热稳定迭代形式作为对照依据。

### [R2] Shobe, Tucker & Barnhart (2017) — The SPACE 1.0 model
- **书目**：Charles M. Shobe, Gregory E. Tucker, Katherine R. Barnhart. *Geoscientific Model Development*, 10, 4577–4604, 2017. DOI: [10.5194/gmd-10-4577-2017](https://doi.org/10.5194/gmd-10-4577-2017)
- **开放全文**：[Copernicus GMD PDF](https://gmd.copernicus.org/articles/10/4577/2017/gmd-10-4577-2017.pdf)；Landlab 组件
- **状态**：`全文已核对`（§3.1、§4.1–4.3）
- **具体支持的结论**：
  - §4.1 Eq. (1)–(3)：水柱泥沙守恒 `∂(c_s h)/∂t = E_s + (1-F_f)E_r - D_s - ∂(Q_s/w)/∂x`；关键假设 `∂(c_s h)/∂t = 0`（作者指出这会限制到水文过程尺度适用性）。
  - §4.2 Eq. (4)–(6)：`η = R + H`，`∂H/∂t = (D_s - E_s)/(1-φ)`，`∂R/∂t = U - E_r`（岩石孔隙率假定 0）。
  - §4.3 Eq. (7)–(8)：`E_s = [K_s q S^n - ω_cs](1 - e^{-H/H*})`，`E_r = [K_r q S^n - ω_cr] e^{-H/H*}`；`q = Q/w`，推荐 `q = k_q A^m`（`m ≈ 0.5`），`w ∝ √Q`；`H*` 为河床粗糙度长度；`F_f` 为基岩破碎后永久悬移的细颗粒体积分数。
  - §3.1：对比 Exner 型与侵蚀—沉积型两种质量守恒路线；SPACE 选择后者以显式计算泥沙侵蚀与沉积，而非依赖通量散度。
  - 推导出 detachment-limited、transport-limited 与混合条件下的稳态解析解，并给出与坡面扩散耦合的 2D 演化示例。
- **假设与局限**：单粒径粗颗粒、固定河宽闭合、水柱准稳态；`q = A^m` 形式的量纲平衡需由系数吸收（审稿意见亦指出过该点）。
- **本项目采用**：Phase 2 基岩—沉积物耦合主模型（首版取 `F_f = 0`、`w ∝ √Q`、阈值项非负截断）。

### [R3] Tarboton (1997) — A new method for the determination of flow directions and upslope areas in grid digital elevation models
- **书目**：David G. Tarboton. *Water Resources Research*, 33(2), 309–319, 1997. DOI: [10.1029/96WR03137](https://doi.org/10.1029/96WR03137)
- **开放全文**：[Utah State University 作者 PDF](http://hydrology.usu.edu/dtarb/96wr03137.pdf)；[TauDEM 文档](https://hydrology.usu.edu/taudem/taudem5/help53/DInfinityFlowDirections.html)
- **状态**：`全文已核对`（§D∞ 定义、Eq. 1–6、Upslope Areas）
- **具体支持的结论**：
  - 以中心单元和 8 邻域构成的 8 个平面三角面计算最陡下坡向量，`s₁ = (e₀-e₁)/d₁`、`s₂ = (e₁-e₂)/d₂`、坡向 `r = atan(s₂/s₁)`、坡度 `s = √(s₁²+s₂²)`，必要时沿面边界截断（Eq. 1–5）；流向角 `θ ∈ [0, 2π)`（Eq. 6）。
  - 流量按流向角接近程度在构成该三角面的**两个**下坡邻域间按比例分配；上坡面积用递归/拓扑序累积 `AREA(i,j) = 1 + Σ p_neighbor · AREA(neighbor)`。
  - 指出 D8 引入栅格方向偏差、Quinn et al. (1991) MFD 按坡度比例分配会引入过度扩散；用圆形圆锥解析例比较 D8、MS、Lea、DEMON、D∞。
  - 洼地与平地先用 D8 型填洼预处理，再对未解析单元赋予指向已解析等高邻域的方向以避免环。
- **假设与局限**：block-centered 网格表示；平坦区域与洼地仍需前处理；纯流向分配，不含侵蚀或沉积。
- **本项目采用**：Phase 1 的对照路由方案，以及"圆锥解析例"作为水文单元测试设计依据。

### [R4] Braun & Deal (2023) — 题名差异待确认
- **Issue #1 原题名**："A new implicit approach to modeling bedrock river incision with a threshold for erosion", *JGR: Earth Surface*, DOI `10.1029/2023JF007140`
- **核对结果（以 DOI 为准的实际发表信息）**：Jean Braun & Eric Deal (2023), **"Implicit Algorithm for Threshold Stream Power Incision Model"**, *Journal of Geophysical Research: Earth Surface*, 128(10), e2023JF007140. DOI: [10.1029/2023JF007140](https://doi.org/10.1029/2023JF007140)
- **出版页**：[AGU/Wiley](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2023JF007140)；[GFZ 机构库](https://gfzpublic.gfz.de/pubman/item/item_5022769_5)
- **状态**：`出版页已核对`（摘要、Key Points、正文可见段落与 GFZ 元数据；全文 PDF 下载返回 403，未逐式核对 Eq. 27）
- **具体支持的结论**：
  - 基于 Deal et al. (2018) Eq. 25 的阈值流功率长期平均侵蚀率 `<E>`（含流量变率、阈值 Ψ、`a = 3n/2`），推广 Braun & Willett (2013) FastScape 的 O(n) 隐式算法（TS-SPIM）。
  - 用 Newton-Raphson 求非线性方程根；在多数参数下无条件收敛、无需满足 CFL 条件，小/大时间步均准确；阈值随坡度上升且流量变率低时存在窄收敛域例外，收敛速率正比于坡度指数 `n`。
  - 用于量化侵蚀阈值对造山带后造山衰减时长的影响。
- **必须标注的差异**：Issue #1 给出的题名与 DOI `10.1029/2023JF007140` 的实际题名不一致。本设计**以 DOI 对应原文为准**，建议审查时同步修订 Issue 文本。
- **本项目采用**：Phase 4 隐式求解与阈值下切候选；Phase 2 首版用显式阈值 SPIM + CFL 保护，不依赖本文未逐式核对的方程。

### [R5] McDonald & Cordonnier (2026) — Stochastic geomorphological transport for terrain erosion simulation
- **书目**：Nicholas McDonald, Guillaume Cordonnier. *ACM Transactions on Graphics*, 45(4), Article 78, pp. 1–12, July 2026. DOI: [10.1145/3811336](https://doi.org/10.1145/3811336)
- **开放全文**：[Inria HAL hal-05627837v1](https://inria.hal.science/hal-05627837v1/file/2026_siggraph_geomorphological_transport.pdf)；开源实现：[github.com/erosiv/geotransport](https://github.com/erosiv/geotransport)
- **状态**：`全文已核对`（摘要、§1、§3、§4.1 与结果段）
- **具体支持的结论**：
  - 用并行、随机、基于粒子（grid-free Monte Carlo）的输运方案，在地质时间尺度同时输运水、泥沙、岩崩及其速度场；将速度场输运纳入动量守恒，推广 Stream Power Law 的速度假设。
  - 作者称其求解质量与动量守恒方程，可产生辫状河、曲流、三角洲等结构；消融实验显示去掉动量守恒后曲流消失、河道无宽度。
  - 指出 Eulerian 网格离散会带来显著方向性伪影与分辨率依赖。
- **假设与局限**：随机粒子方案；本项目要求固定种子可复现，其统计收敛与回归容差需要额外设计；计算与实现成本明显高于网格法。
- **本项目采用**：**仅列为 Phase 4 高级过程研究**，明确不作为首版依赖（与 Issue #1 一致）。

### [R6] Monsalve et al. (2025) — RiverBedDynamics v1.0
- **书目**：Angel D. Monsalve, Samuel R. Anderson, Nicole M. Gasparini, Elowyn M. Yager. *Geoscientific Model Development*, 18(11), 3427–3451, 2025. DOI: [10.5194/gmd-18-3427-2025](https://doi.org/10.5194/gmd-18-3427-2025)
- **开放全文**：[Copernicus GMD PDF](https://gmd.copernicus.org/articles/18/3427/2025/gmd-18-3427-2025.pdf)
- **状态**：`全文已核对`（摘要、§3、§3.3 Eq. 22）
- **具体支持的结论**：
  - Landlab 组件，基于 Exner 方程模拟 2D 河床高程与粒径分布（GSD）演化：`(1 - λ_p) ∂η/∂t = -(∂q_b,x/∂x + ∂q_b,y/∂y)`（Eq. 22），`λ_p` 为床沙孔隙率；采用显式格式求解。
  - 与 Landlab `OverlandFlow` 水动力求解器耦合，计算局部剪切应力、床沙输运率与 GSD；解析解与合成流域对比验证床面升降与粒径变化。
  - 适用时间尺度为单次洪水至年际形态变化，而非纯地质长期演化。
- **本项目采用**：Phase 4 多粒径/地层纹理扩展参考；Phase 2 泥沙通量离散采用同类"入流减出流"守恒思想，但不引入水动力求解器。

### [R7] Huftier et al. (2026) — Terrain synthesis and authoring based on iso-contours
- **书目**：Benoit Huftier, Hugo Schott, Eric Galin, Óscar Argudo, Adrien Peytavie, Eric Guérin. *Computer Graphics Forum*, 45(2), e70389, 2026. DOI: [10.1111/cgf.70389](https://doi.org/10.1111/cgf.70389)
- **开放出版页**：[Wiley 开放获取](https://onlinelibrary.wiley.com/doi/full/10.1111/cgf.70389)；[UPC/Recercat 记录](https://recercat.cat/handle/2117/462696?show=full)
- **状态**：`摘要/元数据已核对`（已核对开放获取页摘要与 Introduction/Related work 可见段落；未取得完整 PDF 逐节核对 Open Eden Growth 与 marching-triangles 细节）
- **具体支持的结论**：
  - 以嵌套等高线作为紧凑矢量地形表示，通过 inward Open Eden Growth 生成等高线，再用 marching-triangles 重建 TIN；支持 warp、坡度调制、平滑等直接编辑，并可重建高程图供下游侵蚀与放大处理。
  - 纯程序化、无训练阶段，可复现性优于学习类方法；作者指出多数现有方法仍依赖网格高程图，实时合成通常限于 1024²，放大技术可达 4096²。
- **本项目采用**：Phase 3+ 可选结构输入/编辑方案；**未核对的方程与实现细节不作为 Phase 0 设计依据**。

## 2. 补充参考（核对后用于具体算法）

| 编号 | 文献 | 核对来源 | 支持的具体结论 |
|---|---|---|---|
| [S1] | Barnes, Lehman & Mulla (2014), *Priority-flood: An optimal depression-filling and watershed-labeling algorithm for digital elevation models*, Computers & Geosciences 62, 117–127, DOI [10.1016/j.cageo.2013.04.024](https://doi.org/10.1016/j.cageo.2013.04.024) | [arXiv HTML 全文](https://arxiv.org/html/1511.04463v1)、Landlab 文档引用 | 从边界用优先队列向内浸没，得到无洼地 DEM；整型 O(n)、浮点 O(n log₂ n)（改进变体 O(m log₂ m)）；可改编为流域标记与 depression carving（breaching）。`全文已核对` |
| [S2] | Holmgren (1994), *Multiple flow direction algorithms for runoff modelling in grid based elevation models: an empirical evaluation*, Hydrological Processes 8(4), 327–334, DOI [10.1002/hyp.3360080405](https://doi.org/10.1002/hyp.3360080405) | FastScape 参考文献页 + Schott 2024 §4.1 引用 | MFD 坡度指数 `p` 的提出与经验评估；Schott 2024 采用 `p = 1.3`。`摘要/元数据已核对`（未取得全文） |
| [S3] | Braun & Willett (2013), *A very efficient O(n), implicit and parallel method to solve the stream power equation governing fluvial incision and landscape evolution*, Geomorphology 180, 170–179, DOI [10.1016/j.geomorph.2012.10.008](https://doi.org/10.1016/j.geomorph.2012.10.008) | FastScape 参考文献页 + Braun & Deal 2023 引用 | O(n) 隐式并行 SPIM 求解器（FastScape），是 TS-SPIM 的基础。`摘要/元数据已核对` |
| [S4] | Whipple & Tucker (1999), *Dynamics of the stream-power river incision model: Implications for height limits of mountain ranges, landscape response timescales, and research needs*, JGR: Solid Earth 104(B8), 17661–17674, DOI [10.1029/1999JB900120](https://doi.org/10.1029/1999JB900120) | [CSDMS 参考库](https://csdms.colorado.edu/wiki/Reference:Reference-000091)、[CU Boulder 机构库](https://vivo-cub.colorado.edu/display/pubid_83820) + Schott 2024 §4.2 引用 | 标准 stream power 形式 `∂h/∂t = U - K A^m S^n`，典型 `m/n = 0.5`。`元数据已核对，未取得全文` |
| [S5] | Deal et al. (2018), DOI [10.1002/2017JF004393](https://doi.org/10.1002/2017JF004393) | Braun & Deal 2023 摘要/正文引用 | 含流量变率与侵蚀阈值的长期平均流功率侵蚀 formulation（Braun & Deal 2023 Eq. 1 引其 Eq. 25）。`通过 R4 出版页核对引用` |

## 3. 核对局限与诚信声明

1. **未核对的全文**：[R4] Braun & Deal (2023) 的出版 PDF 在本机下载被拒（HTTP 403），仅核对出版页摘要、Key Points、可见正文段落与 GFZ 元数据，未逐式验证 Eq. 27；[R7] Huftier et al. (2026) 仅核对开放获取页的摘要与可见引言段。
2. **题名差异**：[R4] 在 Issue #1 中的题名与 DOI 实际题名不符，已在 §1 明确标注。
3. **论文数据 ≠ 本项目数据**：[R1] 的 `256² → 8192²` 与硬件配置、[R2]/[R6] 的解析解验证结果均为论文作者报告，不作为本项目的性能或正确性实测。Phase 0 未运行数值算法，因此本 PR 不提供性能数字。
4. **后续审查要求**：进入 Phase 1 之前，若决定采用 D∞ 或 TIN 等高线表示，须先补齐 [R3] 与 [R7] 的全文逐节核对。
