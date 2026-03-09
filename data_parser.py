import astropy.units as u
from astropy.coordinates import SkyCoord
import pandas as pd

def main():
    # Load the CSV data downloaded from Gaia
    df = pd.read_csv('Gaia Data/gaia_subset_pandas.csv')

    print(len(df), "rows loaded from CSV.")

    # distance in parsec (simple inversion)
    df = df[df['parallax'] > 0]   # just in case
    distance_pc = 1000.0 / df['parallax']    # parsec

    print(len(df), "rows with valid parallax for distance calculation.")

    # Get the coordinates in the ICRS frame (RA, Dec, Distance)
    sc = SkyCoord(ra=df['ra'].values * u.deg,
                dec=df['dec'].values * u.deg,
                distance=distance_pc.values * u.pc,
                frame='icrs')

    # Sky Coordinates are in ICRS by default
    # ICRS is a non-rotating frame centered in the solar system, 
    # while Galactic coordinates are centered on the Milky Way's center and aligned with the disk. 
    # For visualization, we often want Galactocentric Cartesian coordinates (x,y,z) where the Sun is at (x,y,z) = (-8.2 kpc, 0, 0) approximately.

    # transform to Galactocentric Cartesian (x,y,z)
    galcen = sc.transform_to('galactocentric')   # astropy default Galactocentric frame

    # Add coordinates efficiently using pd.concat
    coords_df = pd.DataFrame({
        'x_pc': galcen.x.to(u.pc).value,
        'y_pc': galcen.y.to(u.pc).value,
        'z_pc': galcen.z.to(u.pc).value
    })
    df = pd.concat([df, coords_df], axis=1)

    df.to_csv('Gaia Data/gaia_subset_with_xyz.csv', index=False)