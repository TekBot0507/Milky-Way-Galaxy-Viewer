import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

def main():
    # Load the data
    df = pd.read_csv('Gaia Data/gaia_subset_with_xyz.csv')

    # Get x, y, z coordinates
    x = df['x_pc'].values
    y = df['y_pc'].values
    z = df['z_pc'].values

    print(f"Loaded {len(df)} stars")
    print(f"\nX range: {x.min():.0f} to {x.max():.0f} pc (span: {x.max()-x.min():.0f})")
    print(f"Y range: {y.min():.0f} to {y.max():.0f} pc (span: {y.max()-y.min():.0f})")
    print(f"Z range: {z.min():.0f} to {z.max():.0f} pc (span: {z.max()-z.min():.0f})")

    # Print first few rows to verify data
    print("\nFirst 5 rows:")
    print(df[['x_pc', 'y_pc', 'z_pc']].head())

    # Create subplots to visualize different projections
    fig, axes = plt.subplots(1, 1, figsize=(14, 12))

    # 3D-ish view (distance from galactic center)
    r = np.sqrt(x**2 + y**2 + z**2)
    axes.scatter(x, y, c=z, s=5, cmap='viridis', alpha=0.6)
    axes.set_xlabel('X (pc)')
    axes.set_ylabel('Y (pc)')
    axes.set_title('X-Y colored by Z')
    axes.grid(True, alpha=0.3)
    axes.set_aspect('equal')
    cbar = plt.colorbar(axes.collections[0], ax=axes)
    cbar.set_label('Z (pc)')

    plt.tight_layout()
    plt.show()
