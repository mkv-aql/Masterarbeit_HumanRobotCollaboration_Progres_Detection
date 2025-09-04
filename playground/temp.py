__author__ = 'mkv-aql'
import matplotlib.pyplot as plt
import numpy as np

# Example particle size distribution data
particle_sizes = np.linspace(0, 20, 100)  # Particle sizes (x-axis)
cumulative_distribution = 100 / (1 + np.exp(-0.5 * (particle_sizes - 9.5)))  # S-shaped cumulative distribution

# Key points (e.g., d10, d25, d50, d75, d90)
d10 = 5.5
d25 = 7.1
d50 = 9.5
d75 = 12.6
d90 = 16.2

# Span and other metrics
span = d90 - d10
relative_span = span / d50
quartile_ratio = d75 / d25

# Plot cumulative distribution
plt.figure(figsize=(10, 6))
plt.plot(particle_sizes, cumulative_distribution, 'r-', label='Cumulative Distribution')
plt.grid(True)

# Annotate key points
plt.axvline(x=d10, color='blue', linestyle='--', alpha=0.7)
plt.axvline(x=d25, color='blue', linestyle='--', alpha=0.7)
plt.axvline(x=d50, color='blue', linestyle='--', alpha=0.7)
plt.axvline(x=d75, color='blue', linestyle='--', alpha=0.7)
plt.axvline(x=d90, color='blue', linestyle='--', alpha=0.7)

# Text annotations for key points
plt.text(d10, 10, r"$d_{10} = 5.5 \, nm$", color='blue', fontsize=10)
plt.text(d25, 25, r"$d_{25} = 7.1 \, nm$", color='blue', fontsize=10)
plt.text(d50, 50, r"$d_{50} = 9.5 \, nm$", color='blue', fontsize=10)
plt.text(d75, 75, r"$d_{75} = 12.6 \, nm$", color='blue', fontsize=10)
plt.text(d90, 90, r"$d_{90} = 16.2 \, nm$", color='blue', fontsize=10)

# Text box for calculated metrics
stats_text = (
    f"Span = $d_{{90}} - d_{{10}} = {span:.1f} \, nm$\n"
    f"Relative Span = $\\text{{Span}} / d_{{50}} = {relative_span:.2f}$\n"
    f"Quartile Ratio = $d_{{75}} / d_{{25}} = {quartile_ratio:.2f}$\n"
    f"Median Diameter = $d_{{50}} = {d50:.1f} \, nm$"
)
plt.text(17, 50, stats_text, fontsize=10, color='blue')

# Plot customization
plt.title("Cumulative Undersize Distribution", fontsize=14)
plt.xlabel(r"$d \, \text{in nm}$", fontsize=12)
plt.ylabel("Cumulative Distribution (%)", fontsize=12)
plt.ylim(0, 100)
plt.legend(loc='lower right')
plt.tight_layout()

# Show plot
plt.show()
