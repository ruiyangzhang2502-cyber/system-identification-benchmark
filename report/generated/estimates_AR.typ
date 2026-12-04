#v(0.2em)
#block(breakable: false)[
#align(center)[#text(size: 9.5pt, weight: "bold")[表 2　AR 噪声场景下的参数估计结果]]
#v(0.25em)
#align(center)[#block(breakable: false)[#table(
    columns: 6,
    align: center,
    stroke: 0.45pt + luma(185),
    inset: (x: 6pt, y: 4.5pt),
    table.header([算法], [$a_1$], [$a_2$], [$b_1$], [$b_2$], [误差范数 RMS]),
    [真值], [−1.5], [0.7], [1.0], [0.5], [—],
    [RLS], [−1.5752], [0.7582], [0.9953], [0.4160], [0.1270],
    [RML], [−1.4996], [0.7027], [0.9966], [0.4955], [0.0063],
    [SG], [−1.2042], [0.3910], [0.1500], [0.5761], [0.9546],
    [MISG], [−1.4054], [0.5879], [0.5206], [0.4903], [0.5014],
)]]
#v(0.15em)
#align(center)[#text(size: 8.3pt, fill: luma(95))[注：估计值为末段 1000 点的平均值；误差范数为末段 RMS 值。]]
]
#v(0.6em)
