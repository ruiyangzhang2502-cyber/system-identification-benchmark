"""由实验结果生成 Typst 表格片段，并编译中文 PDF 报告。"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / "report"
GEN_DIR = REPORT_DIR / "generated"
RESULT_JSON = ROOT / "results" / "tables" / "results.json"
PDF_NAME = "系统辨识_关键算法与对比报告.pdf"

CASE_CN = {"AR": "AR 噪声", "MA": "MA 噪声", "ARMA": "ARMA 噪声"}
ALGO_ORDER = ("RLS", "RML", "SG", "MISG")


def _num(x, nd=4):
    """文本模式数值：使用排版减号。"""
    return f"{x:.{nd}f}".replace("-", "−")


def _mathnum(x, nd=1):
    """数学模式数值：使用 ASCII 减号。"""
    return f"{x:.{nd}f}"


def _table(header, rows):
    """生成一个居中、不跨页的 Typst 表格。"""
    lines = [
        "#align(center)[#block(breakable: false)[#table(",
        f"    columns: {len(header)},",
        "    align: center,",
        "    stroke: 0.45pt + luma(185),",
        "    inset: (x: 6pt, y: 4.5pt),",
        "    table.header(" + ", ".join(f"[{h}]" for h in header) + "),",
    ]
    for row in rows:
        lines.append("    " + ", ".join(f"[{cell}]" for cell in row) + ",")
    lines.append(")]]")
    return "\n".join(lines)


def _decorate(caption, body, note=None):
    """表题 + 表体 + 表注，整体防止跨页。"""
    parts = [
        f'#align(center)[#text(size: 9.5pt, weight: "bold")[{caption}]]',
        "#v(0.25em)",
        body,
    ]
    if note:
        parts.append("#v(0.15em)")
        parts.append(
            f'#align(center)[#text(size: 8.3pt, fill: luma(95))[{note}]]')
    inner = "\n".join(parts)
    return ("#v(0.2em)\n#block(breakable: false)[\n" + inner +
            "\n]\n#v(0.6em)\n")


def make_settings_table(settings):
    t = settings["theta_true"]
    truth = (f"$a_1={_mathnum(t[0])}$，$a_2={_mathnum(t[1])}$，"
             f"$b_1={_mathnum(t[2])}$，$b_2={_mathnum(t[3])}$")
    rows = [
        ("数据长度", f"$N = {settings['N']}$"),
        ("输入信号", "u(k) ∼ N(0, 1)"),
        ("驱动噪声", f"e(k) ∼ N(0, {settings['sigma_e']}²)"),
        ("噪声系数", f"{settings['noise_coef']}（AR / MA / ARMA）"),
        ("随机种子", f"${settings['seed']}$（全场景共用 $u$、$e$）"),
        ("真值参数", truth),
        ("初始估计", "$hat(theta)(0) = 0$"),
        ("RLS 初始协方差", "$P_0 = 10^4 I$，$lambda = 1$"),
        ("RML 初始协方差", "对象 $10^4 I$；噪声 $10^2 I$"),
        ("RML 预热步数", f"${settings['rml_warmup']}$ 步（等价 RLS 初值）"),
        ("MISG 新息长度", f"$p = {settings['misg_p']}$"),
        ("评价窗口", f"末段 ${settings['tail']}$ 点（参数均值与 RMS 误差）"),
    ]
    body = _table(("参数", "取值"), rows)
    return _decorate("表 1　实验参数设置", body)


def make_estimate_table(case, res_case, table_no, theta_true):
    header = ("算法", "$a_1$", "$a_2$", "$b_1$", "$b_2$", "误差范数 RMS")
    rows = [("真值",) + tuple(_num(v, 1) for v in theta_true) + ("—",)]
    for algo in ALGO_ORDER:
        entry = res_case[algo]
        final = entry["final"]
        rows.append((algo, _num(final["a1"]), _num(final["a2"]),
                     _num(final["b1"]), _num(final["b2"]),
                     _num(entry["err_rms"])))
    body = _table(header, rows)
    caption = f"表 {table_no}　{CASE_CN[case]}场景下的参数估计结果"
    note = "注：估计值为末段 1000 点的平均值；误差范数为末段 RMS 值。"
    return _decorate(caption, body, note)


def make_rml_noise_table(rml_noise):
    header = ("噪声场景", "$c_1$ 估计值", "$d_1$ 估计值",
              "$c_1$ 真值", "$d_1$ 真值")
    truth = {"AR": ("—", "−0.6"), "MA": ("0.6", "—"),
             "ARMA": ("0.6", "−0.6")}
    rows = []
    for case in ("AR", "MA", "ARMA"):
        nn = rml_noise[case]
        c_est = _num(nn["c1"], 3) if nn["c1"] is not None else "—"
        d_est = _num(nn["d1"], 3) if nn["d1"] is not None else "—"
        rows.append((CASE_CN[case] + "场景", c_est, d_est,
                     truth[case][0], truth[case][1]))
    body = _table(header, rows)
    note = ("注：— 表示该场景不含对应噪声参数；$c_1$、$d_1$ 为 "
            "$C(z^(-1)) = 1 + c_1 z^(-1)$、"
            "$D(z^(-1)) = 1 + d_1 z^(-1)$ 的系数。")
    return _decorate("表 5　RML 噪声模型参数估计", body, note)


def build_report():
    """读取 results.json，生成表格片段并调用 Typst 编译 PDF。"""
    data = json.loads(RESULT_JSON.read_text(encoding="utf-8"))
    GEN_DIR.mkdir(parents=True, exist_ok=True)

    settings = data["settings"]
    (GEN_DIR / "settings.typ").write_text(
        make_settings_table(settings), encoding="utf-8")

    for table_no, case in enumerate(("AR", "MA", "ARMA"), start=2):
        text = make_estimate_table(case, data["results"][case],
                                   table_no, settings["theta_true"])
        (GEN_DIR / f"estimates_{case}.typ").write_text(text,
                                                       encoding="utf-8")

    (GEN_DIR / "rml_noise.typ").write_text(
        make_rml_noise_table(data["rml_noise"]), encoding="utf-8")

    typst = shutil.which("typst")
    if typst is None:
        raise RuntimeError("未找到 typst 可执行文件，请确认已加入 PATH")

    out_pdf = REPORT_DIR / PDF_NAME
    subprocess.run(
        [typst, "compile", "--root", str(ROOT),
         str(REPORT_DIR / "main.typ"), str(out_pdf)],
        check=True,
    )
    return out_pdf
