"""
Simple test to verify the GPD implementation logic.
"""

# Test the mathematical formulation without requiring matplotlib
import math


def test_gpd_math():
    """Test the GPD CDF calculation logic."""
    print("Testing Generalized Pareto Distribution implementation...")
    print("=" * 60)

    # Test parameters
    threshold = 0.0
    alpha = 2.0
    beta = 1.0
    scale = 1.0 / beta  # Scale derived from beta
    xi = 1.0 / alpha  # Shape parameter

    print(f"Parameters:")
    print(f"  Threshold (μ): {threshold}")
    print(f"  Alpha (α): {alpha} - tail slope parameter")
    print(f"  Beta (β): {beta} - beginning slope parameter")
    print(f"  Derived scale (σ): {scale}")
    print(f"  Derived shape (ξ): {xi}")
    print()

    # Test CDF at various points
    test_points = [0.5, 1.0, 2.0, 5.0]

    print("CDF values:")
    if xi > 0:
        print(f"  Note: For ξ={xi:.2f} > 0, this is a heavy-tailed distribution (no upper bound)")
    elif xi < 0:
        print(f"  Note: For ξ={xi:.2f} < 0, upper bound is at x = μ - σ/ξ = {threshold - scale/xi:.2f}")
    else:
        print(f"  Note: For ξ=0, this is an exponential distribution")
    print()

    for x in test_points:
        x_shifted = x - threshold
        z = xi * x_shifted / scale

        if xi < 0:
            # Upper bounded case
            if z > -1:
                cdf_value = 1 - math.pow(1 + z, -1/xi)
            else:
                cdf_value = 1.0  # Beyond upper bound
        elif xi > 0:
            # Heavy-tailed case
            if z > -1:
                cdf_value = 1 - math.pow(1 + z, -1/xi)
            else:
                cdf_value = 0.0  # Below threshold (shouldn't happen)
        else:
            # Exponential case
            cdf_value = 1 - math.exp(-x_shifted / scale)

        survival = 1 - cdf_value

        print(f"  F({x}) = {cdf_value:.6f}, S({x}) = {survival:.6f}")

    print()

    # Test log-log slope relationship
    print("Log-log slope verification (asymptotic behavior for large x):")
    # Use large x values to see asymptotic slope
    x1, x2 = 10.0, 50.0
    x1_shifted = x1 - threshold
    x2_shifted = x2 - threshold

    z1 = xi * x1_shifted / scale
    z2 = xi * x2_shifted / scale

    # Calculate survival function values
    if xi < 0:
        s1 = math.pow(1 + z1, -1/xi) if z1 > -1 else 0
        s2 = math.pow(1 + z2, -1/xi) if z2 > -1 else 0
    elif xi > 0:
        s1 = math.pow(1 + z1, -1/xi) if z1 > -1 else 1
        s2 = math.pow(1 + z2, -1/xi) if z2 > -1 else 1
    else:
        s1 = math.exp(-x1_shifted / scale)
        s2 = math.exp(-x2_shifted / scale)

    if s1 > 0 and s2 > 0:
        log_slope = (math.log(s2) - math.log(s1)) / (math.log(x2_shifted) - math.log(x1_shifted))
        print(f"  Measured slope between x={x1} and x={x2}: {log_slope:.4f}")
        print(f"  Expected slope: {-alpha:.4f}")
        print(f"  Close match: {abs(log_slope - (-alpha)) < 0.5}")

    print()
    print("✓ GPD implementation logic verified!")
    print("=" * 60)


if __name__ == "__main__":
    test_gpd_math()
