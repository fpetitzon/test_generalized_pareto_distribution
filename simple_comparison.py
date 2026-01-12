"""
Simplified comparison showing the key differences clearly.
"""

import numpy as np
import matplotlib.pyplot as plt


def cdf_current(x, threshold, alpha, beta):
    """Current (correct) implementation."""
    x = np.asarray(x)
    result = np.zeros_like(x, dtype=float)
    mask = x >= threshold
    x_shifted = x[mask] - threshold
    scale = 1.0 / beta
    xi = 1.0 / alpha
    z = xi * x_shifted / scale
    valid = z > -1
    result[mask] = np.where(valid, 1 - np.power(1 + z, -1/xi), 0.0)
    return result


def cdf_threshold_norm(x, threshold, alpha, beta):
    """Threshold-normalized (proposed) implementation."""
    x = np.asarray(x)
    result = np.zeros_like(x, dtype=float)
    if threshold == 0:
        return result * np.nan  # Invalid
    mask = x >= threshold
    result[mask] = 1 - (1.0 + beta/alpha * (x[mask]/threshold - 1.0))**(-alpha)
    return result


# Create comparison with 3 clear cases
fig, axes = plt.subplots(1, 3, figsize=(18, 5))
fig.suptitle('CDF Comparison: When Are They Different?', fontsize=16, fontweight='bold')

cases = [
    {"threshold": 1.0, "alpha": 2.0, "beta": 1.0, "title": "threshold = 1\n(EQUIVALENT)"},
    {"threshold": 2.0, "alpha": 2.0, "beta": 1.0, "title": "threshold = 2\n(DIFFERENT)"},
    {"threshold": 5.0, "alpha": 3.0, "beta": 2.0, "title": "threshold = 5\n(VERY DIFFERENT)"},
]

for idx, params in enumerate(cases):
    threshold = params["threshold"]
    alpha = params["alpha"]
    beta = params["beta"]
    title = params["title"]

    # Generate x values
    x = np.linspace(threshold - 1, threshold + 10/beta, 500)

    # Calculate CDFs
    cdf_cur = cdf_current(x, threshold, alpha, beta)
    cdf_tn = cdf_threshold_norm(x, threshold, alpha, beta)

    ax = axes[idx]
    ax.plot(x, cdf_cur, 'b-', linewidth=3, label='Current (correct)', alpha=0.8)
    ax.plot(x, cdf_tn, 'r--', linewidth=3, label='Threshold-normalized', alpha=0.8)
    ax.axvline(threshold, color='gray', linestyle=':', alpha=0.5, linewidth=2)

    ax.grid(True, alpha=0.3)
    ax.set_xlabel('x', fontsize=12)
    ax.set_ylabel('CDF', fontsize=12)
    ax.set_title(title, fontsize=13, fontweight='bold')
    ax.legend(fontsize=10)
    ax.set_ylim(-0.05, 1.05)

    # Add parameter info
    info_text = f'μ={threshold}, α={alpha}, β={beta}'
    ax.text(0.98, 0.02, info_text, transform=ax.transAxes,
           fontsize=10, verticalalignment='bottom', horizontalalignment='right',
           bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.7))

    # Add max difference
    diff = np.abs(cdf_cur - cdf_tn)
    max_diff = np.nanmax(diff[np.isfinite(diff)])
    diff_text = f'Max |diff|: {max_diff:.4f}'
    color = 'green' if max_diff < 0.001 else 'red'
    ax.text(0.02, 0.98, diff_text, transform=ax.transAxes,
           fontsize=11, verticalalignment='top', fontweight='bold',
           bbox=dict(boxstyle='round', facecolor=color, alpha=0.6))

plt.tight_layout()
plt.savefig('simple_cdf_comparison.png', dpi=150, bbox_inches='tight')
print("Simplified comparison saved as 'simple_cdf_comparison.png'")
plt.show()
