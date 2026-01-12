# CDF Implementation Comparison Summary

## Quick Answer: Are They Equivalent?

**NO** - The two implementations are **NOT equivalent** except when `threshold = 1`.

## Mathematical Comparison

### Current Implementation (Correct)
```
scale = 1/β
ξ = 1/α
z = β * (x - μ) / α
CDF = 1 - (1 + z)^(-α)
CDF = 1 - (1 + β(x - μ)/α)^(-α)
```

### Threshold-Normalized Implementation (Proposed)
```
CDF = 1 - (1 + β/α * (x/μ - 1))^(-α)
CDF = 1 - (1 + β(x - μ)/(αμ))^(-α)
```

## Key Difference

The critical difference is an **extra division by μ (threshold)**:

- **Current**: `(x - μ) / α`
- **Proposed**: `(x - μ) / (α * μ)`

This extra `1/μ` factor changes the scale of the distribution.

## Visual Evidence from Plots

The comparison plot (`cdf_comparison.png`) shows 6 test cases:

1. **threshold=1, α=2, β=1**: ✅ IDENTICAL (max diff: ~0.000000)
2. **threshold=0, α=2, β=1**: ❌ Proposed version fails (division by zero)
3. **threshold=2, α=2, β=1**: ❌ DIFFERENT (max diff: ~0.213)
4. **threshold=1, α=3, β=2**: ✅ IDENTICAL (max diff: ~0.000000)
5. **threshold=5, α=3, β=2**: ❌ DIFFERENT (max diff: ~0.553)
6. **threshold=0.5, α=1.5, β=0.5**: ❌ DIFFERENT (max diff: ~0.190)

## Conclusion

The two implementations produce:
- **Same results** only when `threshold = 1`
- **Different results** for all other threshold values
- **Failure** when `threshold = 0` (proposed version)

The **current implementation** in `pareto_app.py` is the correct one, following the standard Generalized Pareto Distribution formula with proper scale parameterization.

## Why the Threshold-Normalized Version is Incorrect

The threshold-normalized version attempts to use relative position `x/μ` instead of absolute exceedance `x - μ`. This is not consistent with the standard GPD formulation where:

1. The distribution models exceedances above a threshold
2. The scale parameter controls the spread of exceedances
3. The shape parameter controls tail behavior

Normalizing by the threshold value itself changes the fundamental scale relationship and is not mathematically equivalent to the standard GPD definition.
