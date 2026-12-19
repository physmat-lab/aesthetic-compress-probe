# aesthetic-compress-probe

Measure the exact **Perceptual Lossless (`L_inf < 1/255`)** and **Compositional Saliency Retention** Pareto frontier of any image or rendered frame.

## Why?

Average PSNR hides catastrophic local edge artifacts, while naive compression destroys compositional focus before pixel RMSE looks bad. `aesthetic-compress-probe` evaluates spectral compression budgets against two hard perceptual invariants:

1. **8-bit Lossless Ceiling (`max_abs_err < 1/255 ≈ 0.00392`)** — guaranteed indistinguishable on standard 8-bit displays.
2. **Spatial Gradient Saliency & Golden-Focus Density** — ensures visual structure survives aggressive redundancy removal.

## Quick Start

```bash
pip install -e .

# Run on built-in optical-composition test scene
aesthetic-compress-probe --out results/

# Evaluate your own render or photograph
aesthetic-compress-probe --image frame.png --out results/
```

## Live Showcase & Licensing

- **Empirical Lab Portal & 4K Benchmarks**: https://physmat-lab.github.io/
- **Commercial Licensing & Custom GPU / Optics / AI Optimization**: `fanmo2004@outlook.com`

## License

MIT — MoFan · PhysMat Lab (`fanmo2004@outlook.com`)
