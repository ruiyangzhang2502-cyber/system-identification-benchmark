"""四种递推辨识算法的实现。

系统模型（方程误差形式）:
    A(z^-1) y(k) = B(z^-1) u(k) + w(k)
    A = 1 + a1 z^-1 + a2 z^-2,   B = b1 z^-1 + b2 z^-2
回归向量:
    phi(k) = [-y(k-1), -y(k-2), u(k-1), u(k-2)]^T
参数向量:
    theta = [a1, a2, b1, b2]^T
噪声模型（仅 RML 使用）:
    w(k) = C(z^-1)/D(z^-1) e(k),  C = 1 + c1 z^-1,  D = 1 + d1 z^-1

算法:
    rls  — 递推最小二乘（Recursive Least Squares）
    sg   — 递推随机梯度（Stochastic Gradient）
    misg — 多新息随机梯度（Multi-Innovation Stochastic Gradient）
    rml  — 递推极大似然 / 递推预测误差（Recursive Maximum Likelihood）
"""

from __future__ import annotations

import numpy as np

NA = 2           # A 多项式阶次
NB = 2           # B 多项式阶次
N_PAR = NA + NB  # 待辨识参数个数


def make_regressor(y, u, k):
    """构造 k 时刻的回归向量 phi(k)（历史不足时按 0 处理）。"""
    phi = np.zeros(N_PAR)
    for i in range(1, NA + 1):
        if k - i >= 0:
            phi[i - 1] = -y[k - i]
    for j in range(1, NB + 1):
        if k - j >= 0:
            phi[NA + j - 1] = u[k - j]
    return phi


def rls(y, u, p0=1e4):
    """递推最小二乘（RLS）。

    更新公式:
        eps(k) = y(k) - phi^T(k) theta(k-1)
        K(k)   = P(k-1) phi(k) / [1 + phi^T(k) P(k-1) phi(k)]
        theta(k) = theta(k-1) + K(k) eps(k)
        P(k)   = [I - K(k) phi^T(k)] P(k-1)

    参数:
        y, u : 输出 / 输入序列（等长）
        p0   : 初始协方差 P(0) = p0 * I
    返回:
        hist : (N, 4) 每步参数估计
    """
    n = len(y)
    theta = np.zeros(N_PAR)
    P = p0 * np.eye(N_PAR)
    hist = np.zeros((n, N_PAR))
    for k in range(n):
        phi = make_regressor(y, u, k)
        if k >= max(NA, NB):
            eps = y[k] - phi @ theta
            K = P @ phi / (1.0 + phi @ P @ phi)
            theta = theta + K * eps
            P = P - np.outer(K, phi @ P)
        hist[k] = theta
    return hist


def sg(y, u):
    """递推随机梯度（SG）。

    更新公式（归一化步长）:
        r(k)     = r(k-1) + ||phi(k)||^2,  r(0) = 1
        theta(k) = theta(k-1) + phi(k) eps(k) / r(k)

    参数:
        y, u : 输出 / 输入序列（等长）
    返回:
        hist : (N, 4) 每步参数估计
    """
    n = len(y)
    theta = np.zeros(N_PAR)
    r = 1.0
    hist = np.zeros((n, N_PAR))
    for k in range(n):
        phi = make_regressor(y, u, k)
        if k >= max(NA, NB):
            eps = y[k] - phi @ theta
            r += phi @ phi
            theta = theta + phi * eps / r
        hist[k] = theta
    return hist


def misg(y, u, p=5):
    """多新息随机梯度（MISG）。

    每次更新使用最近 p 个新息:
        Phi(p,k) = [phi(k), phi(k-1), ..., phi(k-p+1)]   (4 x p)
        Y(p,k)   = [y(k), y(k-1), ..., y(k-p+1)]^T
        E(p,k)   = Y(p,k) - Phi^T(p,k) theta(k-1)
        r(k)     = r(k-1) + ||phi(k)||^2
        theta(k) = theta(k-1) + Phi(p,k) E(p,k) / r(k)

    参数:
        y, u : 输出 / 输入序列（等长）
        p    : 新息长度（p = 1 时退化为 SG）
    返回:
        hist : (N, 4) 每步参数估计
    """
    n = len(y)
    theta = np.zeros(N_PAR)
    r = 1.0
    hist = np.zeros((n, N_PAR))
    start = max(NA, NB, p - 1)
    for k in range(start, n):
        phi_k = make_regressor(y, u, k)
        Phi = np.empty((N_PAR, p))
        Yp = np.empty(p)
        for i in range(p):
            Phi[:, i] = make_regressor(y, u, k - i)
            Yp[i] = y[k - i]
        E = Yp - Phi.T @ theta
        r += phi_k @ phi_k
        theta = theta + Phi @ E / r
        hist[k] = theta
    return hist


def rml(y, u, noise_model="ARMA", p0=1e4, p_noise0=1e2, clamp=0.9,
        warmup=100):
    """递推极大似然（RML，Gauss-Newton 形式的递推预测误差法）。

    噪声模型 w = C/D e，预测误差:
        eps(k) = (D/C) [y(k) - phi^T(k) theta]
    增广参数 theta_a = [a1, a2, b1, b2, (c1), (d1)]，梯度向量:
        psi_theta = (D/C) phi
        psi_c     = (1/C) eps(k-1)
        psi_d     = -(1/C) w(k-1)
    Gauss-Newton 更新:
        K = P psi / (1 + psi^T P psi),  theta_a += K eps,  P = [I-K psi^T] P

    两阶段策略: 前 warmup 步冻结噪声参数（c1 = d1 = 0），此时算法等价于
    RLS，仅为对象参数提供初值；之后启用噪声参数联合估计。这样做可避免
    初始大协方差暂态使非线性迭代陷入不良局部解。

    noise_model 取值:
        "AR"   : C = 1，仅估计 d1
        "MA"   : D = 1，仅估计 c1
        "ARMA" : 同时估计 c1、d1

    参数:
        p0       : 对象参数初始协方差
        p_noise0 : 噪声参数初始协方差
        clamp    : 噪声参数稳定域约束 |c1|, |d1| <= clamp
        warmup   : 噪声参数预热期步数（此间仅更新对象参数）
    返回:
        hist       : (N, 4) 对象参数估计
        noise_hist : (N, 2) 噪声参数估计 [c1, d1]
    """
    use_c = noise_model in ("MA", "ARMA")
    use_d = noise_model in ("AR", "ARMA")
    if not (use_c or use_d):
        raise ValueError(f"未知噪声模型: {noise_model}")

    n = len(y)
    m = N_PAR + int(use_c) + int(use_d)
    theta = np.zeros(N_PAR)
    c1 = 0.0
    d1 = 0.0
    P = np.diag([p0] * N_PAR + [p_noise0] * (m - N_PAR))

    hist = np.zeros((n, N_PAR))
    noise_hist = np.zeros((n, 2))
    # 滤波器 H = D/C 的输入输出缓存
    yf = np.zeros(n)
    uf = np.zeros(n)
    w_seq = np.zeros(n)     # 方程误差 w
    eps_seq = np.zeros(n)   # 预测误差 eps
    xe_seq = np.zeros(n)    # eps / C
    xw_seq = np.zeros(n)    # w / C
    start = max(NA, NB)

    for k in range(n):
        # 用当前噪声参数估计对输入输出做 H = D/C 滤波
        yf_k = (y[k] - c1 * (yf[k - 1] if k >= 1 else 0.0)
                + d1 * (y[k - 1] if k >= 1 else 0.0))
        uf_k = (u[k] - c1 * (uf[k - 1] if k >= 1 else 0.0)
                + d1 * (u[k - 1] if k >= 1 else 0.0))
        yf[k], uf[k] = yf_k, uf_k

        if k >= start:
            phi = make_regressor(y, u, k)
            w = y[k] - phi @ theta
            eps = w + d1 * w_seq[k - 1] - c1 * eps_seq[k - 1]
            xe = eps - c1 * xe_seq[k - 1]
            xw = w - c1 * xw_seq[k - 1]
            w_seq[k], eps_seq[k] = w, eps
            xe_seq[k], xw_seq[k] = xe, xw

            # 预测误差对参数负梯度的相反数 psi = -d(eps)/d(theta_a)
            psi = np.empty(m)
            for i in range(1, NA + 1):
                psi[i - 1] = -yf[k - i]
            for j in range(1, NB + 1):
                psi[NA + j - 1] = uf[k - j]
            idx = N_PAR
            if use_c:
                psi[idx] = xe_seq[k - 1]
                idx += 1
            if use_d:
                psi[idx] = -xw_seq[k - 1]

            # 预热期仅更新对象参数（噪声参数冻结为 0，等价 RLS）
            if k >= warmup:
                P_use = P
                psi_use = psi
            else:
                P_use = P[:N_PAR, :N_PAR]
                psi_use = psi[:N_PAR]

            K = P_use @ psi_use / (1.0 + psi_use @ P_use @ psi_use)
            delta = K * eps
            theta += delta[:N_PAR]
            if k >= warmup:
                idx = N_PAR
                if use_c:
                    c1 = float(np.clip(c1 + delta[idx], -clamp, clamp))
                    idx += 1
                if use_d:
                    d1 = float(np.clip(d1 + delta[idx], -clamp, clamp))
                P = P - np.outer(K, psi_use @ P_use)
            else:
                P[:N_PAR, :N_PAR] = P_use - np.outer(K, psi_use @ P_use)

        hist[k] = theta
        noise_hist[k] = (c1, d1)
    return hist, noise_hist
