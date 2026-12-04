#v(0.2em)
#block(breakable: false)[
#align(center)[#text(size: 9.5pt, weight: "bold")[表 4　ARMA 噪声场景下的参数估计结果]]
#v(0.25em)
#align(center)[#block(breakable: false)[#table(
    columns: 6,
    align: center,
    stroke: 0.45pt + luma(185),
    inset: (x: 6pt, y: 4.5pt),
    table.header([算法], [$a_1$], [$a_2$], [$b_1$], [$b_2$], [误差范数 RMS]),
    [真值], [−1.5], [0.7], [1.0], [0.5], [—],
    [RLS], [−1.6447], [0.8103], [0.9968], [0.3445], [0.2393],
    [RML], [−1.5103], [0.7073], [1.0013], [0.4960], [0.0134],
    [SG], [−1.2567], [0.4267], [0.0684], [0.6332], [1.0097],
    [MISG], [−1.4334], [0.5984], [0.3974], [0.4183], [0.6201],
)]]
#v(0.15em)
#align(center)[#text(size: 8.3pt, fill: luma(95))[注：估计值为末段 1000 点的平均值；误差范数为末段 RMS 值。]]
]
#v(0.6em)
