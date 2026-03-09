from astroquery.gaia import Gaia
import pandas as pd
import os

import logging
logging.getLogger('astroquery').setLevel(logging.WARNING)

# SELECT TOP 1000 
#     source_id, ra, dec, parallax, parallax_error,pmra, pmdec, phot_g_mean_mag
# FROM gaiadr3.gaia_source
# WHERE parallax IS NOT NULL
#     AND parallax > 0
#     AND parallax_over_error > 5
#     AND phot_g_mean_mag < 18
#     AND l > 0 AND l < 90      -- Galactic longitude range
#     AND b > -10 AND b < 10    -- Galactic latitude range (near Galactic plane)

# Below is the all the available query columns for the gaia_source table in DR3. You can select any subset of these columns in your ADQL query as needed.

# IDENTIFIERS:
# solution_id, designation, source_id, random_index, ref_epoch

# ASTROMETRY:
# ra, ra_error, dec, dec_error, parallax, parallax_error, parallax_over_error

# PROPER MOTION:
# pm, pmra, pmra_error, pmdec, pmdec_error

# ASTROMETRIC CORRELATIONS:
# ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr

# ASTROMETRIC FITTING:
# astrometric_n_obs_al, astrometric_n_obs_ac, astrometric_n_good_obs_al, astrometric_n_bad_obs_al, astrometric_gof_al, astrometric_chi2_al, astrometric_excess_noise, astrometric_excess_noise_sig, astrometric_params_solved, astrometric_primary_flag

# PSEUDOCOLOUR & TRANSITS:
# nu_eff_used_in_astrometry, pseudocolour, pseudocolour_error, ra_pseudocolour_corr, dec_pseudocolour_corr, parallax_pseudocolour_corr, pmra_pseudocolour_corr, pmdec_pseudocolour_corr

# ASTROMETRIC QUALITY:
# astrometric_matched_transits, visibility_periods_used, astrometric_sigma5d_max, matched_transits, new_matched_transits, matched_transits_removed, ipd_gof_harmonic_amplitude, ipd_gof_harmonic_phase, ipd_frac_multi_peak, ipd_frac_odd_win, ruwe

# SCAN DIRECTION:
# scan_direction_strength_k1, scan_direction_strength_k2, scan_direction_strength_k3, scan_direction_strength_k4, scan_direction_mean_k1, scan_direction_mean_k2, scan_direction_mean_k3, scan_direction_mean_k4

# SOURCE QUALITY:
# duplicated_source

# PHOTOMETRY (G, BP, RP):
# phot_g_n_obs, phot_g_mean_flux, phot_g_mean_flux_error, phot_g_mean_flux_over_error, phot_g_mean_mag
# phot_bp_n_obs, phot_bp_mean_flux, phot_bp_mean_flux_error, phot_bp_mean_flux_over_error, phot_bp_mean_mag
# phot_rp_n_obs, phot_rp_mean_flux, phot_rp_mean_flux_error, phot_rp_mean_flux_over_error, phot_rp_mean_mag

# PHOTOMETRY PROCESSING:
# phot_bp_rp_excess_factor, phot_bp_n_contaminated_transits, phot_bp_n_blended_transits, phot_rp_n_contaminated_transits, phot_rp_n_blended_transits, phot_proc_mode, bp_rp, bp_g, g_rp

# RADIAL VELOCITY:
# radial_velocity, radial_velocity_error, rv_method_used, rv_nb_transits, rv_nb_deblended_transits, rv_visibility_periods_used, rv_expected_sig_to_noise, rv_renormalised_gof, rv_chisq_pvalue, rv_time_duration, rv_amplitude_robust, rv_template_teff, rv_template_logg, rv_template_fe_h, rv_atm_param_origin, vbroad, vbroad_error, vbroad_nb_transits, grvs_mag, grvs_mag_error, grvs_mag_nb_transits, rvs_spec_sig_to_noise

# VARIABILITY:
# phot_variable_flag

# COORDINATES:
# l, b, ecl_lon, ecl_lat

# SOURCE CLASSIFICATION:
# in_qso_candidates, in_galaxy_candidates, non_single_star

# DATA AVAILABILITY:
# has_xp_continuous, has_xp_sampled, has_rvs, has_epoch_photometry, has_epoch_rv, has_mcmc_gspphot, has_mcmc_msc, in_andromeda_survey

# CLASS PROBABILITIES:
# classprob_dsc_combmod_quasar, classprob_dsc_combmod_galaxy, classprob_dsc_combmod_star

# GSP-PHOT STELLAR PARAMETERS:
# teff_gspphot, teff_gspphot_lower, teff_gspphot_upper, logg_gspphot, logg_gspphot_lower, logg_gspphot_upper, mh_gspphot, mh_gspphot_lower, mh_gspphot_upper

# GSP-PHOT DISTANCE & EXTINCTION:
# distance_gspphot, distance_gspphot_lower, distance_gspphot_upper, azero_gspphot, azero_gspphot_lower, azero_gspphot_upper, ag_gspphot, ag_gspphot_lower, ag_gspphot_upper, ebpminrp_gspphot, ebpminrp_gspphot_lower, ebpminrp_gspphot_upper

# LIBRARY:
# libname_gspphot

def get_query_adql(max_rows=1000000, rand_index_low=0, rand_index_high=1000):
    return f"""
    SELECT {f"TOP {max_rows}" if max_rows != None else ""} 
        random_index,
        source_id, designation, ra, dec, parallax, l, b,
        phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, bp_rp,
        teff_gspphot, logg_gspphot, mh_gspphot, distance_gspphot,
        classprob_dsc_combmod_star
    FROM gaiadr3.gaia_source
    WHERE parallax IS NOT NULL
        AND parallax > 0
        AND parallax_over_error > 5
        AND phot_g_mean_mag < 18
        AND random_index >= {rand_index_low} AND random_index < {rand_index_high}
    """

def test_gaia_query():
    # Test basic connectivity first
    try:
        simple_query = "SELECT TOP 10 source_id FROM gaiadr3.gaia_source"
        job = Gaia.launch_job_async(simple_query)
        job.wait_for_job_end()
        print("Basic query works!")
    except Exception as e:
        print(f"Error: {e}")

def request_gaia_data(max_rows=1000000, rand_index_low=0, rand_index_high=1000, debug=False):
    adql = get_query_adql(max_rows, rand_index_low, rand_index_high)
    if debug:
        print("Executing ADQL query...")

    job = Gaia.launch_job_async(adql)          # async job (recommended for large queries)
    job.wait_for_job_end()                     # wait for the job to finish

    if debug:
        print("Query completed. Downloading results...")

    r = job.get_results()

    if debug:
        print(f"Retrieved {len(r)} rows.")

    return r

def download_data(start_index=0, step_size=1000, max_index=5000):
    os.makedirs('Gaia Data', exist_ok=True)
    
    for i in range(start_index, max_index, step_size):
        print(f"Querying random_index {i} to {i+step_size}...", end='')
        r = request_gaia_data(max_rows=1000000, rand_index_low=i, rand_index_high=i+step_size)
        df = r.to_pandas()

        print(f"Done!\t Found {len(df)} rows")
        
        # Append mode: write header only for first iteration
        mode = 'w' if i == 0 else 'a'
        header = (i == 0)
        df.to_csv('Gaia Data/gaia_subset_pandas.csv', mode=mode, header=header, index=False)

def main():
    test_gaia_query()
    os.makedirs('Gaia Data', exist_ok=True)

    download_data(step_size=1000, max_index=5000)  # Adjust max_index as needed (max 1 million for Gaia DR3)