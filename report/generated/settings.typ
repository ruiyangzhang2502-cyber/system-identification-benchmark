#v(0.2em)
#block(breakable: false)[
#align(center)[#text(size: 9.5pt, weight: "bold")[表 1　实验参数设置]]
#v(0.25em)
#align(center)[#block(breakable: false)[#table(
    columns: 2,
    align: center,
    stroke: 0.45pt + luma(185),
    inset: (x: 6pt, y: 4.5pt),
    table.header([参数], [取值]),
    [数据长度], [$N = 10000$],
    [输入信号], [u(k) ∼ N(0, 1)],
    [驱动噪声], [e(k) ∼ N(0, 0.5²)],
    [噪声系数], [0.6（AR / MA / ARMA）],
    [随机种子], [$2026$（全场景共用 $u$、$e$）],
    [真值参数], [$a_1=-1.5$，$a_2=0.7$，$b_1=1.0$，$b_2=0.5$],
    [初始估计], [$hat(theta)(0) = 0$],
    [RLS 初始协方差], [$P_0 = 10^4 I$，$lambda = 1$],
    [RML 初始协方差], [对象 $10^4 I$；噪声 $10^2 I$],
    [RML 预热步数], [$100$ 步（等价 RLS 初值）],
    [MISG 新息长度], [$p = 5$],
    [评价窗口], [末段 $1000$ 点（参数均值与 RMS 误差）],
)]]
]
#v(0.6em)
