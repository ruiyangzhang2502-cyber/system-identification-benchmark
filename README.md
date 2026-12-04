# System Identification Benchmark: RLS vs SG vs MISG vs RML

A reproducible comparison of four online parameter-estimation algorithms for ARX systems under correlated noise, with generated figures, result tables, and a compiled technical report.

## Overview

This project studies how correlated noise affects online system identification. The plant is an ARX(2,2) model

```
y_k = a1*y_{k-1} + a2*y_{k-2} + b1*u_{k-1} + b2*u_{k-2} + v_k
```

with true parameters `a1=-1.5, a2=0.7, b1=1.0, b2=0.5`, identified from `N = 10,000` samples (seed `2026`) under three noise scenarios: AR, MA, and ARMA with coefficient `0.6`. The four estimators are:

- **RLS** — recursive least squares
- **SG** — stochastic gradient (LMS-type)
- **MISG** — multi-innovation stochastic gradient (innovation length `p = 5`)
- **RML** — recursive maximum likelihood with an explicit noise model, designed for coloured noise

Every algorithm sees the same input/output data and the same noise realisations per scenario. The comparison follows the classical RLS / SG / MISG / RML line of work in system identification.

## Results

Final parameter error (RMS over the last 1,000 samples):

| Noise | RLS | SG | MISG | RML |
|---|---:|---:|---:|---:|
| AR | 0.127 | 0.955 | 0.501 | **0.0063** |
| MA | 0.0688 | 0.946 | 0.440 | **0.0085** |
| ARMA | 0.239 | 1.010 | 0.620 | **0.0134** |

RML, which models the noise explicitly, is one to two orders of magnitude more accurate under coloured noise. MISG clearly improves over plain SG but remains biased; RLS sits between SG and MISG. Full parameter trajectories and discussion are in `report/report.pdf` (source: `report/main.typ`).

![Final parameter error by algorithm and noise scenario](results/figures/fig6_final_error_rms.png)
![Estimate trajectories under ARMA noise](results/figures/fig4_traj_ARMA.png)

## Repository layout

```
src/                  RLS / SG / MISG / RML implementations, simulation, metrics, plots
run_all.py            one-command experiment driver
report/               Typst report source, generated tables, compiled PDF
results/figures/      result figures (PDF + PNG)
results/tables/       final estimates, result JSON, estimate histories
```

## Reproduce

Requires Python 3.10+ and the packages in `requirements.txt`:

```bash
pip install -r requirements.txt
python run_all.py --skip-report     # experiments + figures + tables
python run_all.py                   # additionally builds report/report.pdf (requires Typst >= 0.13)
```

Figure and table outputs are written under `results/`.

## License

Code: MIT. Figures and report: CC BY-NC-ND 4.0.
