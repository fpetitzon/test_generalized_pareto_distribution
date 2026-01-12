"""
Interactive Generalized Pareto Distribution Viewer

This application displays the Generalized Pareto Distribution (GPD) CDF
in both linear and log-log scale, with interactive parameter controls.

The implementation uses a parameterization where the parameters directly
correspond to the slope behavior on a log-log scale:
- Alpha (α): controls the tail slope (approaches -α as x → ∞)
- Beta (β): controls the beginning slope (scale σ = 1/β)

This differs from the standard Wikipedia implementation.
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider
from matplotlib.gridspec import GridSpec


class GeneralizedParetoDistribution:
    """
    Generalized Pareto Distribution with log-log slope parameterization.

    Parameters:
    -----------
    threshold : float
        The threshold parameter (mu) - minimum value of the distribution
    alpha : float
        First parameter - controls the tail slope on log-log scale
        For heavy-tailed distributions: alpha > 0
        For exponential-like: alpha → ∞
        The tail slope approaches -alpha as x → ∞
    beta : float
        Second parameter - controls the beginning slope on log-log scale
        Larger beta → steeper slope near the threshold (smaller scale)
        Related to scale by: sigma = 1/beta
    """

    def __init__(self, threshold=0.0, alpha=2.0, beta=1.0):
        self.threshold = threshold
        self.alpha = alpha
        self.beta = beta
        # Internal scale parameter computed from beta
        self.scale = 1.0 / beta

    def cdf(self, x):
        """
        Cumulative Distribution Function of the Generalized Pareto Distribution.

        For the log-log slope parameterization:
        - xi = 1/alpha (shape parameter in standard notation)
        - When alpha > 0: heavy-tailed behavior with slope -alpha on log-log scale
        - As alpha → ∞: approaches exponential distribution

        Parameters:
        -----------
        x : array-like
            Values at which to evaluate the CDF

        Returns:
        --------
        array-like
            CDF values
        """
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

            # Check for valid domain
            if xi < 0:
                # Upper bounded case (shouldn't happen with alpha > 0)
                valid = z > -1
                result[mask] = np.where(valid, 1 - np.power(1 + z, -1/xi), 1.0)
            elif xi > 0:
                # Heavy-tailed case (normal case for alpha > 0)
                valid = z > -1
                result[mask] = np.where(valid, 1 - np.power(1 + z, -1/xi), 0.0)
            else:
                # Exponential case (xi = 0)
                result[mask] = 1 - np.exp(-x_shifted / self.scale)

        return result

    def survival_function(self, x):
        """
        Survival function (complementary CDF): S(x) = 1 - F(x)

        This is particularly useful for log-log plots.
        """
        return 1 - self.cdf(x)


class InteractiveParetoViewer:
    """
    Interactive viewer for Generalized Pareto Distribution.

    Displays the CDF in both linear and log-log scale with
    interactive sliders for parameter adjustment.
    """

    def __init__(self):
        # Initial parameters
        self.threshold_init = 0.0
        self.alpha_init = 2.0
        self.beta_init = 1.0

        # Create the figure and subplots
        self.fig = plt.figure(figsize=(14, 8))
        gs = GridSpec(3, 2, figure=self.fig, hspace=0.4, wspace=0.3,
                      left=0.1, right=0.95, top=0.93, bottom=0.15)

        self.ax_linear = self.fig.add_subplot(gs[0:2, 0])
        self.ax_loglog = self.fig.add_subplot(gs[0:2, 1])

        # Create sliders
        self.ax_threshold = self.fig.add_subplot(gs[2, 0])
        self.ax_alpha = self.fig.add_subplot(gs[2, 1])
        self.ax_beta = plt.axes([0.1, 0.05, 0.8, 0.03])

        self.slider_threshold = Slider(
            self.ax_threshold, 'Threshold (μ)',
            -5.0, 5.0, valinit=self.threshold_init, valstep=0.1
        )
        self.slider_alpha = Slider(
            self.ax_alpha, 'Alpha (tail slope)',
            0.1, 10.0, valinit=self.alpha_init, valstep=0.1
        )
        self.slider_beta = Slider(
            self.ax_beta, 'Beta (beginning slope)',
            0.1, 5.0, valinit=self.beta_init, valstep=0.1
        )

        # Connect sliders to update function
        self.slider_threshold.on_changed(self.update)
        self.slider_alpha.on_changed(self.update)
        self.slider_beta.on_changed(self.update)

        # Initial plot
        self.update(None)

        self.fig.suptitle('Generalized Pareto Distribution - Interactive Viewer',
                         fontsize=14, fontweight='bold')

    def update(self, val):
        """Update plots when slider values change."""
        # Get current parameter values
        threshold = self.slider_threshold.val
        alpha = self.slider_alpha.val
        beta = self.slider_beta.val

        # Create distribution object
        gpd = GeneralizedParetoDistribution(threshold, alpha, beta)

        # Generate x values (scale = 1/beta for range calculation)
        scale = 1.0 / beta
        x_max = threshold + 20 * scale
        x_min = threshold - 1
        x_linear = np.linspace(x_min, x_max, 1000)

        # For log-log plot, only use x > threshold
        x_loglog = np.logspace(np.log10(max(threshold + 0.01, 0.01)),
                               np.log10(x_max), 1000)

        # Calculate CDF and survival function
        cdf_linear = gpd.cdf(x_linear)
        survival_loglog = gpd.survival_function(x_loglog)

        # Clear previous plots
        self.ax_linear.clear()
        self.ax_loglog.clear()

        # Plot linear scale
        self.ax_linear.plot(x_linear, cdf_linear, 'b-', linewidth=2, label='CDF')
        self.ax_linear.axvline(threshold, color='r', linestyle='--',
                               alpha=0.5, label=f'Threshold={threshold:.1f}')
        self.ax_linear.grid(True, alpha=0.3)
        self.ax_linear.set_xlabel('x', fontsize=11)
        self.ax_linear.set_ylabel('F(x) - CDF', fontsize=11)
        self.ax_linear.set_title('Linear Scale', fontsize=12, fontweight='bold')
        self.ax_linear.legend(loc='best')
        self.ax_linear.set_ylim(-0.05, 1.05)

        # Add parameter info
        xi = 1.0/alpha
        info_text = f'α={alpha:.2f}, β={beta:.2f}, μ={threshold:.2f}\nσ={scale:.2f}, ξ={xi:.3f}'
        self.ax_linear.text(0.02, 0.98, info_text, transform=self.ax_linear.transAxes,
                           fontsize=9, verticalalignment='top',
                           bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

        # Plot log-log scale (survival function)
        x_plot = x_loglog - threshold
        mask = (x_plot > 0) & (survival_loglog > 0)

        if np.any(mask):
            self.ax_loglog.loglog(x_plot[mask], survival_loglog[mask],
                                 'g-', linewidth=2, label='S(x) = 1 - F(x)')

            # Add reference line showing the slope
            if alpha < 100:
                # Calculate reference line with slope -alpha
                x_ref_start = x_plot[mask][len(x_plot[mask])//4]
                y_ref_start = survival_loglog[mask][len(survival_loglog[mask])//4]
                x_ref = np.array([x_ref_start, x_ref_start * 3])
                y_ref = y_ref_start * (x_ref / x_ref_start) ** (-alpha)
                self.ax_loglog.loglog(x_ref, y_ref, 'r--', linewidth=1.5,
                                     alpha=0.7, label=f'Slope = -{alpha:.2f}')

        self.ax_loglog.grid(True, alpha=0.3, which='both')
        self.ax_loglog.set_xlabel('x - μ (excess over threshold)', fontsize=11)
        self.ax_loglog.set_ylabel('S(x) - Survival Function', fontsize=11)
        self.ax_loglog.set_title('Log-Log Scale', fontsize=12, fontweight='bold')
        self.ax_loglog.legend(loc='best')

        # Calculate actual beginning slope at x = μ + σ
        x_begin = threshold + scale
        slope_begin = -(x_begin) / (scale * (1 + 1/alpha))

        # Add slope info
        slope_text = f'Tail slope: -{alpha:.2f}\nBeginning slope (x=μ+σ): {slope_begin:.2f}'
        self.ax_loglog.text(0.02, 0.02, slope_text, transform=self.ax_loglog.transAxes,
                           fontsize=9, verticalalignment='bottom',
                           bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.5))

        self.fig.canvas.draw_idle()

    def show(self):
        """Display the interactive plot."""
        plt.show()


def main():
    """Main entry point for the application."""
    print("=" * 60)
    print("Generalized Pareto Distribution Interactive Viewer")
    print("=" * 60)
    print("\nThis application displays the GPD CDF with a parameterization")
    print("where the parameters control the slopes on a log-log scale.")
    print("\nParameters:")
    print("  • Threshold (μ): Minimum value of the distribution")
    print("  • Alpha (α): Controls tail slope (slope at x → ∞)")
    print("  • Beta (β): Controls beginning slope (scale = 1/β)")
    print("\nThe log-log plot shows the survival function S(x) = 1 - F(x)")
    print("  • Tail slope: approximately -α for large x")
    print("  • Beginning slope: depends on α, β, and μ")
    print("\nAdjust the sliders to explore different parameter combinations!")
    print("=" * 60)

    viewer = InteractiveParetoViewer()
    viewer.show()


if __name__ == "__main__":
    main()
