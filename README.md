# Generalized Pareto Distribution Interactive Viewer

An interactive Python application for visualizing the Generalized Pareto Distribution (GPD) with a unique parameterization where the parameters directly control the slope behavior on a log-log scale.

## Features

- **Interactive UI**: Real-time parameter adjustment using sliders
- **Dual Visualization**:
  - Linear scale plot showing the CDF
  - Log-log scale plot showing the survival function with slope reference
- **Custom Parameterization**: Parameters represent slopes on log-log scale (differs from standard implementations)

## Parameters

1. **Threshold (μ)**: The minimum value of the distribution (location parameter)
2. **Alpha (α)**: Controls the tail slope on log-log scale
   - For heavy-tailed distributions: α > 0
   - Smaller α → heavier tail
   - Larger α → lighter tail (approaches exponential)
   - The tail slope approaches -α as x → ∞
3. **Beta (β)**: Controls the beginning slope on log-log scale
   - Related to scale by: σ = 1/β
   - Larger β → smaller scale → steeper slope near threshold

## Mathematical Background

This implementation uses a parameterization where:
- The shape parameter ξ = 1/α
- The scale parameter σ = 1/β
- On a log-log scale, the survival function S(x) = 1 - F(x) has:
  - Tail slope ≈ -α (for large x)
  - Beginning slope influenced by β
- For large x, S(x) ∝ x^(-α), making it intuitive to control the tail behavior directly

The CDF is given by:
```
F(x) = 1 - (1 + ξ(x-μ)/σ)^(-1/ξ)  for ξ ≠ 0
where ξ = 1/α and σ = 1/β
```

## Installation

1. Install the required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run the application:
```bash
python pareto_app.py
```

The application will display:
- Left plot: CDF in linear scale
- Right plot: Survival function in log-log scale with slope reference line
- Bottom sliders: Adjust threshold, alpha, and beta parameters

Use the sliders to interactively explore how different parameters affect the distribution shape:
- Adjust alpha to control the tail slope
- Adjust beta to control the beginning slope and scale

## Requirements

- Python 3.7+
- NumPy
- Matplotlib
- SciPy

## Differences from Standard Implementation

Unlike the Wikipedia or scipy.stats implementation which uses (shape, location, scale) parameterization, this implementation directly exposes the log-log slope behavior through two parameters:
- **Alpha (α)**: directly controls the tail slope (slope at x → ∞)
- **Beta (β)**: controls the beginning slope through the scale relationship σ = 1/β

This makes it more intuitive for applications where both tail behavior and near-threshold behavior are important concerns.
