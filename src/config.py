"""实验参数集中配置。

所有可调参数汇总于此，修改后重新运行 ``python run_all.py`` 即可复现全部图表与报告。
"""

# 真值系统 A(z^-1) = 1 + a1 z^-1 + a2 z^-2, B(z^-1) = b1 z^-1 + b2 z^-2
THETA_TRUE = (-1.5, 0.7, 1.0, 0.5)

# 数据规模与噪声
N_SAMPLES = 10000        # 样本数 N
SIGMA_E = 0.5            # 白噪声 e(k) 的标准差
SEED = 2026              # 随机种子（全部场景共用一组 u、e）
NOISE_COEF = 0.6         # AR / MA / ARMA 噪声系数
NOISE_CASES = ("AR", "MA", "ARMA")

# 算法超参数
RLS_P0 = 1e4             # RLS 初始协方差 P(0) = RLS_P0 * I
RML_P0 = 1e4             # RML 对象参数初始协方差
RML_P_NOISE0 = 1e2       # RML 噪声参数初始协方差
RML_CLAMP = 0.9          # RML 噪声参数稳定域约束 |c1|, |d1| <= 0.9
RML_WARMUP = 100         # RML 预热步数：先冻结噪声参数（等价 RLS）再联合估计
MISG_P = 5               # MISG 新息长度 p

# 评价窗口
TAIL = 1000              # 末段统计的样本数（最终估计与 RMS 误差）
