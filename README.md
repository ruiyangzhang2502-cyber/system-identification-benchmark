# System identification under correlated noise

How accurately can an online estimator recover a system's parameters when the noise is correlated over time? This Python benchmark compares four estimators on the same simulated ARX system under three noise models.

[Technical report](report/report.pdf) · [Results CSV](results/tables/final_estimates.csv) · [Estimators](src/algorithms.py) · [Run locally](#run-locally)

## Key results

**Recursive maximum likelihood (RML) had the lowest error in all three scenarios.** Under ARMA noise, RML reduced the error by about 94% relative to recursive least squares (RLS), the next best estimator.

| Noise model | RML | RLS | MISG | SG |
| --- | ---: | ---: | ---: | ---: |
| Autoregressive (AR) | **0.0063** | 0.1270 | 0.5014 | 0.9546 |
| Moving average (MA) | **0.0085** | 0.0688 | 0.4402 | 0.9459 |
| Combined (ARMA) | **0.0134** | 0.2393 | 0.6201 | 1.0097 |

The [error metric](src/metrics.py) is the root mean square of the Euclidean parameter error over the last 1,000 samples. Lower is better.

![RMS parameter error for the four estimators under AR, MA and ARMA noise](results/figures/fig6_final_error_rms.png)

[Parameter trajectories under ARMA noise](results/figures/fig4_traj_ARMA.png) · [Error over time](results/figures/fig5_error_norms.png)

## Approach

The [simulator](src/simulation.py) generates 10,000 samples per scenario using the same input and white noise sequences. The second-order model follows

```math
y_k = -a_1 y_{k-1} - a_2 y_{k-2} + b_1 u_{k-1} + b_2 u_{k-2} + w_k
```

The true parameter vector is `(-1.5, 0.7, 1.0, 0.5)`. The [saved settings](results/tables/settings.csv) use seed 2026 and a noise coefficient of 0.6.

- **RML** receives the correct noise model family and starts estimating its coefficients after 100 samples. This prior knowledge matters when interpreting its advantage.
- **RLS** fits the plant parameters recursively without an explicit noise model.
- **Stochastic gradient (SG)** uses one innovation per update. **Multi-innovation SG (MISG)** uses five and reduces error relative to SG in every scenario.

## Run locally

From the repository root, use Python 3.10 or newer to regenerate the figures and tables in [results/](results/).

```bash
python -m pip install -r requirements.txt
python run_all.py --skip-report
```

To build the [Typst report](report/main.typ) in the same run, use `python run_all.py` instead. Install Typst 0.13 or newer and a Chinese font such as Microsoft YaHei or SimHei first. The build writes a separate PDF named `系统辨识_关键算法与对比报告.pdf` in [report/](report/).

## License

[MIT](LICENSE) covers the code. The report and figures use CC BY-NC-ND 4.0.

[Ruiyang Zhang](https://github.com/ruiyangzhang2502-cyber) · [Sparse recovery solvers](https://github.com/ruiyangzhang2502-cyber/sparse-recovery-solvers)
