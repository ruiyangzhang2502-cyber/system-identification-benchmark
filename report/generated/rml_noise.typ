#v(0.2em)
#block(breakable: false)[
#align(center)[#text(size: 9.5pt, weight: "bold")[表 5　RML 噪声模型参数估计]]
#v(0.25em)
#align(center)[#block(breakable: false)[#table(
    columns: 5,
    align: center,
    stroke: 0.45pt + luma(185),
    inset: (x: 6pt, y: 4.5pt),
    table.header([噪声场景], [$c_1$ 估计值], [$d_1$ 估计值], [$c_1$ 真值], [$d_1$ 真值]),
    [AR 噪声场景], [—], [−0.596], [—], [−0.6],
    [MA 噪声场景], [0.592], [—], [0.6], [—],
    [ARMA 噪声场景], [0.592], [−0.586], [0.6], [−0.6],
)]]
#v(0.15em)
#align(center)[#text(size: 8.3pt, fill: luma(95))[注：— 表示该场景不含对应噪声参数；$c_1$、$d_1$ 为 $C(z^(-1)) = 1 + c_1 z^(-1)$、$D(z^(-1)) = 1 + d_1 z^(-1)$ 的系数。]]
]
#v(0.6em)
