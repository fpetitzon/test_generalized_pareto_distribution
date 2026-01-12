"""
Compare two different CDF implementations for Generalized Pareto Distribution.

This script implements and compares:
1. Current implementation (scale-based approach)
2. Threshold-normalized approach
"""

import numpy as np
import matplotlib.pyplot as plt


class GPD_Current:
    """
    Current implementation from pareto_app.py
    Uses scale = 1/beta parameterization
    """
    def __init__(self, threshold=0.0, alpha=2.0, beta=1.0):
        self.threshold = threshold
        self.alpha = alpha
        self.beta = beta
        self.scale = 1.0 / beta

    def cdf(self, x):
        """Current CDF implementation."""
        x = np.asarray(x)
        result = np.zeros_like(x, dtype=float)

        # Only compute for x >= threshold
        mask = x >= self.threshold
        x_shifted = x[mask] - self.threshold

        if self.alpha > 100:  # Approximate exponential case
            result[mask] = 1 - np.exp(-x_shifted / self.scale)
        else:
            # xi = 1/alpha for our parameterization
            xi = 1.0 / self.alpha
            z = xi * x_shifted / self.scale

            # Heavy-tailed case (normal case for alpha > 0)
            valid = z > -1
            result[mask] = np.where(valid, 1 - np.power(1 + z, -1/xi), 0.0)

        return result


class GPD_ThresholdNormalized:
    """
    Proposed threshold-normalized implementation.
    Normalizes by threshold instead of scale.
    """
    def __init__(self, threshold=0.0, alpha=2.0, beta=1.0):
        self.threshold = threshold
        self.alpha = alpha
        self.beta = beta

    def cdf(self, x):
        """
        Threshold-normalized CDF implementation.
        """
        x = np.asarray(x)
        cdf_values = np.zeros_like(x, dtype=float)
        mask = (x >= self.threshold)

        if self.threshold != 0:
            cdf_values[mask] = 1 - (1.0 + self.beta / self.alpha * (x[mask] / self.threshold - 1.0)) ** (-self.alpha)
        else:
            # Handle threshold = 0 case specially
            # x/threshold - 1 becomes undefined, need alternative formulation
            print("Warning: threshold = 0 causes division by zero in threshold-normalized approach")
            cdf_values[mask] = np.nan

        return cdf_values


def compare_implementations():
    """Compare both implementations with various parameter combinations."""

    # Test cases with different parameter combinations
    test_cases = [
        {"threshold": 1.0, "alpha": 2.0, "beta": 1.0, "title": "threshold=1, α=2, β=1 (Should be equivalent)"},
        {"threshold": 0.0, "alpha": 2.0, "beta": 1.0, "title": "threshold=0, α=2, β=1"},
        {"threshold": 2.0, "alpha": 2.0, "beta": 1.0, "title": "threshold=2, α=2, β=1"},
        {"threshold": 1.0, "alpha": 3.0, "beta": 2.0, "title": "threshold=1, α=3, β=2 (Should be equivalent)"},
        {"threshold": 5.0, "alpha": 3.0, "beta": 2.0, "title": "threshold=5, α=3, β=2"},
        {"threshold": 0.5, "alpha": 1.5, "beta": 0.5, "title": "threshold=0.5, α=1.5, β=0.5"},
    ]

    n_cases = len(test_cases)
    fig, axes = plt.subplots(n_cases, 3, figsize=(16, 4*n_cases))
    fig.suptitle('Comparison of CDF Implementations', fontsize=16, fontweight='bold')

    for idx, params in enumerate(test_cases):
        threshold = params["threshold"]
        alpha = params["alpha"]
        beta = params["beta"]
        title = params["title"]

        # Create distributions
        gpd_current = GPD_Current(threshold, alpha, beta)
        gpd_threshold_norm = GPD_ThresholdNormalized(threshold, alpha, beta)

        # Generate x values
        if threshold > 0:
            x = np.linspace(threshold - 1, threshold + 20/beta, 1000)
        else:
            x = np.linspace(-1, 20/beta, 1000)

        # Calculate CDFs
        cdf_current = gpd_current.cdf(x)
        cdf_threshold_norm = gpd_threshold_norm.cdf(x)

        # Plot 1: Current implementation
        ax1 = axes[idx, 0] if n_cases > 1 else axes[0]
        ax1.plot(x, cdf_current, 'b-', linewidth=2, label='Current (scale-based)')
        ax1.axvline(threshold, color='r', linestyle='--', alpha=0.5, label=f'threshold={threshold}')
        ax1.grid(True, alpha=0.3)
        ax1.set_xlabel('x')
        ax1.set_ylabel('CDF')
        ax1.set_title(f'Current Implementation\n{title}')
        ax1.legend()
        ax1.set_ylim(-0.05, 1.05)

        # Plot 2: Threshold-normalized implementation
        ax2 = axes[idx, 1] if n_cases > 1 else axes[1]
        ax2.plot(x, cdf_threshold_norm, 'g-', linewidth=2, label='Threshold-normalized')
        ax2.axvline(threshold, color='r', linestyle='--', alpha=0.5, label=f'threshold={threshold}')
        ax2.grid(True, alpha=0.3)
        ax2.set_xlabel('x')
        ax2.set_ylabel('CDF')
        ax2.set_title(f'Threshold-Normalized Implementation\n{title}')
        ax2.legend()
        ax2.set_ylim(-0.05, 1.05)

        # Plot 3: Difference
        ax3 = axes[idx, 2] if n_cases > 1 else axes[2]
        difference = cdf_current - cdf_threshold_norm
        ax3.plot(x, difference, 'r-', linewidth=2, label='Difference')
        ax3.axhline(0, color='k', linestyle='-', alpha=0.3)
        ax3.axvline(threshold, color='r', linestyle='--', alpha=0.5)
        ax3.grid(True, alpha=0.3)
        ax3.set_xlabel('x')
        ax3.set_ylabel('Current - Threshold-normalized')
        ax3.set_title(f'Difference\n{title}')
        ax3.legend()

        # Add max difference text
        max_diff = np.nanmax(np.abs(difference[np.isfinite(difference)]))
        ax3.text(0.05, 0.95, f'Max |diff|: {max_diff:.6f}',
                transform=ax3.transAxes, verticalalignment='top',
                bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.7))

    plt.tight_layout()
    plt.savefig('cdf_comparison.png', dpi=150, bbox_inches='tight')
    print("Plot saved as 'cdf_comparison.png'")
    plt.show()


def print_mathematical_comparison():
    """Print mathematical formulas for both approaches."""
    print("=" * 70)
    print("MATHEMATICAL COMPARISON OF CDF IMPLEMENTATIONS")
    print("=" * 70)
    print("\n1. CURRENT IMPLEMENTATION (scale-based):")
    print("-" * 70)
    print("   scale = 1/β")
    print("   ξ = 1/α")
    print("   z = ξ * (x - μ) / scale = (1/α) * (x - μ) / (1/β)")
    print("   z = β * (x - μ) / α")
    print("   CDF = 1 - (1 + z)^(-1/ξ)")
    print("   CDF = 1 - (1 + β(x - μ)/α)^(-α)")
    print()
    print("2. THRESHOLD-NORMALIZED IMPLEMENTATION:")
    print("-" * 70)
    print("   CDF = 1 - (1 + β/α * (x/μ - 1))^(-α)")
    print("   CDF = 1 - (1 + β(x - μ)/(αμ))^(-α)")
    print()
    print("3. KEY DIFFERENCE:")
    print("-" * 70)
    print("   Current:             divides (x - μ) by α")
    print("   Threshold-normalized: divides (x - μ) by (α * μ)")
    print()
    print("   These are EQUIVALENT only when μ = 1")
    print()
    print("   When μ ≠ 1:")
    print("   - Threshold-normalized has an extra 1/μ factor")
    print("   - This changes the scale of the distribution")
    print("   - The survival function will decay at a different rate")
    print("=" * 70)
    print()


if __name__ == "__main__":
    print_mathematical_comparison()
    compare_implementations()
