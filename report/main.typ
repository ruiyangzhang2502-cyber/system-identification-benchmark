#set document(title: "系统辨识关键算法与对比报告")
#set page(
  paper: "a4",
  margin: (top: 2.2cm, bottom: 2.2cm, x: 2.0cm),
  numbering: "1",
  header: align(right)[#text(size: 8.5pt, fill: luma(130))[系统辨识关键算法与对比实验]],
)

#set text(
  font: ("Microsoft YaHei", "SimHei"),
  size: 10.5pt,
  lang: "zh",
  region: "cn",
)
#set par(justify: true, leading: 0.68em, spacing: 1.08em)
#set heading(numbering: "1.1")
#show heading.where(level: 1): set text(size: 14.5pt, weight: "bold", fill: rgb("#1F3864"))
#show heading.where(level: 2): set text(size: 12pt, fill: rgb("#1F3864"))
#set figure(supplement: [图], numbering: "1")
#show raw: set text(font: ("Consolas", "Microsoft YaHei"), size: 8.2pt)
#show raw.where(block: true): it => block(
  fill: luma(246),
  inset: 7pt,
  radius: 3pt,
  width: 100%,
  it,
)

#align(center)[
  #v(1.0em)
  #text(size: 20pt, weight: "bold", fill: rgb("#1F3864"))[系统辨识关键算法与对比实验报告]
  #v(0.45em)
  #text(size: 11.5pt, fill: luma(70))[AR / MA / ARMA 有色噪声下 RLS、RML、SG、MISG 的性能对比]
  #v(0.3em)
  #text(size: 9.5pt, fill: luma(110))[2026 年 12 月 1 日]
]
#v(0.6em)
#block(fill: luma(246), radius: 3pt, inset: 10pt, width: 100%)[
  #text(size: 9.5pt)[
    *摘要*　针对二阶 ARX 对象在自回归（AR）、滑动平均（MA）与自回归滑动平均（ARMA）三类有色噪声下的参数辨识问题，
    构建统一的递推仿真框架，对比递推最小二乘（RLS）、递推极大似然（RML）、递推随机梯度（SG）与多新息随机梯度（MISG）四种算法。
    仿真采用 $N = 10000$ 点数据，四种算法在同一组输入与同一噪声实现上运行。
    结果表明：RML 能正确建模噪声结构，三种场景下参数误差范数仅 0.006～0.013，噪声参数 $c_1$、$d_1$ 均收敛到真值附近；
    RLS 收敛最快，但在有色噪声下存在明显偏差（末段 RMS 0.069～0.239）；SG 收敛极慢（0.946～1.010），
    MISG 以新息长度 $p = 5$ 将误差降至 0.440～0.620，但仍向 RLS 的有偏极限收敛。
  ]
]

#v(0.5em)
#outline(title: [目录], depth: 2)
#pagebreak()

= 系统模型与噪声场景

被辨识对象为二阶 ARX 系统（方程误差形式）：

$ A(z^(-1)) y(k) = B(z^(-1)) u(k) + w(k) $

其中

$ A(z^(-1)) = 1 + a_1 z^(-1) + a_2 z^(-2), quad B(z^(-1)) = b_1 z^(-1) + b_2 z^(-2) $

真值参数为 $a_1 = -1.5$、$a_2 = 0.7$、$b_1 = 1.0$、$b_2 = 0.5$。输入 $u(k)$ 为标准正态白噪声，
驱动噪声 $e(k)$ 服从 $N(0, 0.5^2)$，样本数 $N = 10000$，随机种子取 2026；
三种噪声场景与四种算法共用同一组 $u(k)$、$e(k)$，以保证对比公平。

三种噪声场景的构造如下，其中 $w(k)$ 为方程误差：

#align(center)[#table(
  columns: (auto, auto, auto),
  align: center,
  stroke: 0.45pt + luma(185),
  inset: (x: 7pt, y: 4.5pt),
  table.header([场景], [递推定义], [传递形式]),
  [AR（系统误差自回归）], [$w(k) = 0.6 w(k-1) + e(k)$], [$w = e / (1 - 0.6 z^(-1))$],
  [MA（滑动平均）], [$w(k) = e(k) + 0.6 e(k-1)$], [$w = (1 + 0.6 z^(-1)) e$],
  [ARMA（滑动自回归）], [$w(k) = 0.6 w(k-1) + e(k) + 0.6 e(k-1)$], [$w = ((1 + 0.6 z^(-1)) / (1 - 0.6 z^(-1))) e$],
)]

= 四种递推算法

统一记号：回归向量 $phi(k) = [-y(k-1), -y(k-2), u(k-1), u(k-2)]^T$，
参数向量 $theta = [a_1, a_2, b_1, b_2]^T$，初始估计 $hat(theta)(0) = 0$。

== 递推最小二乘（RLS）

RLS 直接对 ARX 回归模型做递推最小二乘，更新公式为

$ epsilon(k) = y(k) - phi^T(k) hat(theta)(k-1) $

$ K(k) = (P(k-1) phi(k)) / (1 + phi^T(k) P(k-1) phi(k)) $

$ hat(theta)(k) = hat(theta)(k-1) + K(k) epsilon(k) $

$ P(k) = [I - K(k) phi^T(k)] P(k-1) $

取 $P(0) = 10^4 I$、遗忘因子 $lambda = 1$。RLS 不考虑噪声颜色，在有色噪声下收敛到有偏的最小二乘解。

== 递推随机梯度（SG）

SG 用归一化随机梯度代替最小二乘增益：

$ r(k) = r(k-1) + phi^T(k) phi(k), quad r(0) = 1 $

$ hat(theta)(k) = hat(theta)(k-1) + (phi(k) epsilon(k)) / r(k) $

其收敛速度远慢于 RLS，且渐近收敛到与 RLS 相同的有偏解。

== 多新息随机梯度（MISG）

MISG 在每个时刻同时利用最近 $p$ 个新息，构造数据矩阵与新息向量：

$ Phi_p(k) = [phi(k), phi(k-1), ..., phi(k-p+1)] $

$ Y_p(k) = [y(k), y(k-1), ..., y(k-p+1)]^T $

$ E_p(k) = Y_p(k) - Phi_p^T(k) hat(theta)(k-1) $

$ hat(theta)(k) = hat(theta)(k-1) + (Phi_p(k) E_p(k)) / r(k) $

取新息长度 $p = 5$（$p = 1$ 时退化为 SG）。多新息机制提高了数据利用率，因此收敛明显快于 SG，但渐近解仍为有偏的最小二乘解。

== 递推极大似然（RML）

RML 在对象模型之外同时辨识噪声模型 $w = C(z^(-1)) / D(z^(-1)) e$，
其中 $C = 1 + c_1 z^(-1)$、$D = 1 + d_1 z^(-1)$。预测误差为

$ epsilon(k) = (D(z^(-1))) / (C(z^(-1))) [y(k) - phi^T(k) hat(theta)(k-1)] $

采用 Gauss–Newton 形式的递推预测误差更新，增广参数 $theta_a = [theta^T, (c_1), (d_1)]^T$，
梯度向量为

$ psi_theta = (D / C) phi, quad psi_c = (1 / C) epsilon(k-1), quad psi_d = -(1 / C) w(k-1) $

$ K = (P psi) / (1 + psi^T P psi), quad theta_a (k) = theta_a (k-1) + K epsilon, quad P(k) = [I - K psi^T] P(k-1) $

噪声模型按场景选择：AR 场景仅估计 $d_1$（$C = 1$），MA 场景仅估计 $c_1$（$D = 1$），ARMA 场景同时估计 $c_1$、$d_1$。
噪声参数约束在 $|c_1|, |d_1| <= 0.9$ 内。为避免初始大协方差暂态使非线性迭代陷入不良局部解，
算法前 100 步冻结噪声参数（此时等价于 RLS），之后启用噪声参数联合估计（两阶段预热）。

= 关键算法模型代码

以下代码清单直接读取自仿真框架源文件，保证报告中的代码与实际运行代码完全一致。

== 仿真模型（simulation.py）

#raw(read("/src/simulation.py"), lang: "python", block: true)

== 递推算法（algorithms.py）

#raw(read("/src/algorithms.py"), lang: "python", block: true)

= 仿真设置与评价指标

#include "generated/settings.typ"

评价指标定义如下。记第 $k$ 步参数误差为

$ e(k) = sqrt((hat(theta)(k) - theta)^T (hat(theta)(k) - theta)) $

最终参数估计取末段 $T = 1000$ 点的平均值，误差指标取末段 RMS：

$ E_"RMS" = (1 / T sum_(k=N-T+1)^N e(k)^2)^(1/2) $

= 实验结果与分析

== 输入输出数据

#figure(
  image("/results/figures/fig1_data_example.pdf", width: 92%),
  caption: [ARMA 噪声场景下的输入输出数据（前 800 点）],
  gap: 0.3em,
)

图 1 给出 ARMA 场景下的输入与输出序列。输入为宽带激励，输出中叠加了明显的有色噪声起伏，
是后续对比三种噪声场景下算法鲁棒性的基础。

== AR 噪声场景

#figure(
  image("/results/figures/fig2_traj_AR.pdf", width: 100%),
  caption: [AR 噪声场景下四种算法的参数估计轨迹（纵轴按 $k >= 200$ 的数据范围设定）],
  gap: 0.3em,
)

#include "generated/estimates_AR.typ"

在 AR 噪声场景中，RLS 在约 100 步内快速收敛，但稳定在 $(-1.575, 0.758, 0.995, 0.416)$，
与真值存在系统性偏差，末段 RMS 为 0.127。RML 在预热后正确辨识出噪声参数 $d_1 = -0.596$
（真值 $-0.6$），参数收敛到 $(-1.500, 0.703, 0.997, 0.496)$，误差降至 0.006。
SG 与 MISG 在 $N = 10000$ 内均未达到稳态，MISG（误差 0.501）明显快于 SG（0.955）。

== MA 噪声场景

#figure(
  image("/results/figures/fig3_traj_MA.pdf", width: 100%),
  caption: [MA 噪声场景下四种算法的参数估计轨迹（纵轴按 $k >= 200$ 的数据范围设定）],
  gap: 0.3em,
)

#include "generated/estimates_MA.typ"

MA 噪声下 RLS 的偏差（RMS 0.069）小于 AR 场景，说明偏差大小与噪声的自相关结构有关。
RML 估计出 $c_1 = 0.592$（真值 $0.6$），参数误差 0.008，显著优于 RLS。
SG、MISG 的误差分别为 0.946 与 0.440，仍处于向最小二乘有偏极限缓慢收敛的过程中。

== ARMA 噪声场景

#figure(
  image("/results/figures/fig4_traj_ARMA.pdf", width: 100%),
  caption: [ARMA 噪声场景下四种算法的参数估计轨迹（纵轴按 $k >= 200$ 的数据范围设定）],
  gap: 0.3em,
)

#include "generated/estimates_ARMA.typ"

ARMA 噪声的相关性最强，RLS 的偏差也最大（RMS 0.239），尤其 $b_2$ 估计为 0.345（真值 0.5）。
RML 同时辨识 $c_1 = 0.592$、$d_1 = -0.586$，参数误差仅 0.013。
SG 与 MISG 同样表现为慢收敛，MISG 误差 0.620 约为 SG（1.010）的 60%。

== 综合对比

#figure(
  image("/results/figures/fig5_error_norms.pdf", width: 100%),
  caption: [三种噪声场景下的参数误差范数曲线（对数坐标）],
  gap: 0.3em,
)

#figure(
  image("/results/figures/fig6_final_error_rms.pdf", width: 88%),
  caption: [三种噪声场景下各算法的末段 RMS 参数误差范数],
  gap: 0.3em,
)

#include "generated/rml_noise.typ"

从图 5、图 6 与表 5 可以得到如下规律：

- *RML 精度最高且三种场景一致*：误差范数 0.006～0.013，比 RLS 低约 8～20 倍；
  噪声参数估计误差绝对值不超过 0.015，说明递推极大似然正确利用了噪声模型结构。
- *RLS 最快但稳健性最差*：约百步内收敛，但有色噪声使其收敛到有偏解；偏差随噪声自相关增强而增大，
  ARMA 场景最明显。RLS 不建模噪声，是其固有局限。
- *SG 收敛极慢*：$10^4$ 步后误差仍在 0.95～1.01，图 5 中 SG 曲线几乎水平；
  其渐近解与 RLS 相同，只是收敛速率远低，需要更长的数据或更充分的激励。
- *MISG 有效加速*：相同步长规则下，$p = 5$ 使误差相比 SG 降低约 39%～53%，
  但仍未达到稳态，且渐近极限同样是有偏的最小二乘解。

= 结论

1. 在 AR、MA、ARMA 三类有色噪声下，RML（带两阶段预热的递推预测误差法）均能获得接近真值的参数估计，
   并准确辨识噪声模型参数，是四类算法中精度最高、一致性最好的方法；代价是需要已知噪声模型结构并承担更高的计算量。
2. RLS 计算简单、收敛最快，但噪声有色时存在不可消除的渐近偏差，偏差幅度与噪声自相关结构密切相关（ARMA 场景 RMS 0.239 为三者最大）。
3. SG 的归一化步长导致收敛极慢，在 $N = 10000$ 的典型数据量下远未收敛；MISG 通过 $p = 5$ 的多新息机制显著加速，
   但仍受同一有偏极限约束。若采用梯度类算法，建议扩大数据量或提高输入激励强度。
4. 实际选型建议：精度优先且噪声结构可建模时选 RML；需要极低计算量与快速响应时可选 RLS（接受有色噪声偏差）；
   SG/MISG 更适合大参数规模或对每步计算量敏感的场景。

#pagebreak()
= 附录：复现说明

本报告的全部结果可由一条命令复现：

#raw("python run_all.py", lang: "bash", block: true)

- 环境：Python 3.13，NumPy、Matplotlib；PDF 由 Typst 0.15 编译生成。
- 全部仿真参数集中在 `src/config.py`；图表输出至 `results/figures/`，数据表输出至 `results/tables/`。
- 随机种子固定为 2026，重复运行可得到完全一致的结果。
- 报告中的表格由脚本从 `results/tables/results.json` 自动生成，代码清单直接读取源文件，保证数据与代码一致。
