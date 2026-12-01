# (C) Copyright Ludovic Delchambre, STAR institute, University of Liège, Belgium, 2026
#
# This file is subject to the terms and conditions defined in LICENSE.txt,
# which is a part of this source code package. No part of the package,
# including this file, may be copied, modified, propagated or distributed except
# according to the terms contained in the file LICENSE.txt

"""
Download the files needed by test_xp_mean_spectrum.py.

@author: Ludovic Delchambre <ldelchambre@uliege.be>
"""
from astroquery.gaia import GaiaClass
import numpy as np

# Connect to the Gaia archive
Gaia = GaiaClass(gaia_tap_server='https://gea.esac.esa.int/', 
                 gaia_data_server='https://gea.esac.esa.int/', 
                 verbose=False)
Gaia.login()

# Do four queries:
#  1) Retrieve grav_lens spectra with BP and RP spectra
#  2) Retrieve grav_lens spectra with BP spectrum but no RP spectrum
#  3) Retrieve grav_lens spectra with RP spectrum but no BP spectrum
#  4) Retrieve grav_lens spectra without BP/RP spectra
job1 = Gaia.launch_job("select top 3 source_id"
                       "  from user_dr4int6.grav_lens_component"
                       "  where bp_flux is not null and rp_flux is not null"
                       "  order by g_mag")
job2 = Gaia.launch_job("select top 1 source_id"
                       "  from user_dr4int6.grav_lens_component"
                       "  where bp_flux is not null and rp_flux is null"
                       "  order by g_mag")
job3 = Gaia.launch_job("select top 1 source_id"
                       "  from user_dr4int6.grav_lens_component"
                       "  where bp_flux is null and rp_flux is not null"
                       "  order by g_mag")
job4 = Gaia.launch_job("select top 1 source_id"
                       "  from user_dr4int6.grav_lens_component"
                       "  where bp_flux is null and rp_flux is null"
                       "  order by g_mag")

# Merge the results of the four queries
source_ids =  np.concatenate((
    job1.get_results().columns[0].compressed(),
    job2.get_results().columns[0].compressed(),
    job3.get_results().columns[0].compressed(),
    job4.get_results().columns[0].compressed()
    ))

# Save the set of source_ids in a CSV file
np.savetxt("source_ids.csv", source_ids, fmt='%d', delimiter=',', header='source_id', comments='')

# The five types of file format that can be retrieved from Datalink
formats= ['votable', 'csv', 'ecsv','votable_plain', 'fits']

# Download the MEAN_SPECTRUM_XP_GRAVLENS products of the sources in Datalink
# for each supported format.
for format in formats:
  dl_dict = Gaia.load_data(ids=source_ids, 
                           data_release='Gaia DR4',
                           data_structure='RAW', # 'INDIVIDUAL' or 'RAW'
                           retrieval_type='MEAN_SPECTRUM_XP_GRAVLENS', # 'EPOCH_PHOTOMETRY', 'MEAN_SPECTRUM_RVS', 'MCMC_GSP_PHOT', 'EPOCH_ASTROMETRY', 'EPOCH_SPECTRUM_RVS', 'EPOCH_ASTROMETRY_CROWDED_FIELD',             'EPOCH_PHOTOMETRY_CROWDED_FIELD', 'EPOCH_IMAGE', 'EPOCH_PHOTOMETRY_CCD', 'EPOCH_SPECTRUM_XP_SSO', 'EPOCH_SPECTRUM_XP_CROWDING', 'MEAN_SPECTRUM_XP', 'EPOCH_SPECTRUM_XP', 'CROWDED_FIELD_IMAGE', 'EPOCH_ASTROMETRY_BRIGHT', 'MEAN_SPECTRUM_XP_GRAVLENS', 'EPOCH_FLAGS_NSS', 'EPOCH_PARAMETERS_RVS_SINGLE', 'EPOCH_PARAMETERS_RVS_DOUBLE', 'EPOCH_FLAGS_VARI'
                           linking_parameter='SOURCE_ID', # SOURCE_ID, TRANSIT_ID, IMAGE_ID
                           avoid_datatype_check=False,
                           format=format, # 'votable', 'csv', 'ecsv','votable_plain', and 'fits'
                           dump_to_file=True,
                           overwrite_output_file=True,
                           verbose=True)

# Downloaded files must then be extracted and renamed to test.xml, test.csv, test.ecsv, test_plain.xml and test.fits
