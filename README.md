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

- **Empirical Lab Portal & 4K Benchmarks**: https://physmatlab.com/
- **Commercial Licensing & Custom GPU / Optics / AI Optimization**: `licensing@physmatlab.com`

## License

MIT — PhysMat Lab (`hello@physmatlab.com`)
---

## Hosted Zero-Login MCP, Base Mainnet x402 & PhysMat Lab Commercial Suite

- **Remote MCP Gateway (Zero Login Free Tier)**: `https://api.physmatlab.com/mcp` — [Live Sandbox & Setup](https://physmatlab.com/mcp.html?utm_source=github&utm_medium=readme&utm_campaign=aesthetic-compress-probe)
- **Official Base Mainnet x402 Signal Mesh**: [`https://api.physmatlab.com/.well-known/x402.json`](https://api.physmatlab.com/.well-known/x402.json) (PayAI gasless EIP-3009 USDC, `.05–.25/call` + 5 free live samples)
- **Commercial Licensing & Custom Pipelines**: [Pricing ($19–,500)](https://physmatlab.com/pricing.html?utm_source=github&utm_medium=readme&utm_campaign=aesthetic-compress-probe) · [Enterprise NDA & 4-Modality Data](https://physmatlab.com/enterprise.html?utm_source=github&utm_medium=readme&utm_campaign=aesthetic-compress-probe)