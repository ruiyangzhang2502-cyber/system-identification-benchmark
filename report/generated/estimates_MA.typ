#v(0.2em)
#block(breakable: false)[
#align(center)[#text(size: 9.5pt, weight: "bold")[表 3　MA 噪声场景下的参数估计结果]]
#v(0.25em)
#align(center)[#block(breakable: false)[#table(
    columns: 6,
    align: center,
    stroke: 0.45pt + luma(185),
    inset: (x: 6pt, y: 4.5pt),
    table.header([算法], [$a_1$], [$a_2$], [$b_1$], [$b_2$], [误差范数 RMS]),
    [真值], [−1.5], [0.7], [1.0], [0.5], [—],
    [RLS], [−1.5366], [0.7364], [0.9949], [0.4548], [0.0688],
    [RML], [−1.4968], [0.7006], [0.9950], [0.4940], [0.0085],
    [SG], [−1.1967], [0.4000], [0.1592], [0.5763], [0.9459],
    [MISG], [−1.4050], [0.6047], [0.5810], [0.5097], [0.4402],
)]]
#v(0.15em)
#align(center)[#text(size: 8.3pt, fill: luma(95))[注：估计值为末段 1000 点的平均值；误差范数为末段 RMS 值。]]
]
#v(0.6em)
