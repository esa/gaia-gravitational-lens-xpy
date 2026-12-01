# (C) Copyright Ludovic Delchambre, STAR institute, University of Liège, Belgium, 2026
#
# This file is subject to the terms and conditions defined in LICENSE.txt,
# which is a part of this source code package. No part of the package,
# including this file, may be copied, modified, propagated or distributed except
# according to the terms contained in the file LICENSE.txt

"""
GravLens test suite.

@author: Ludovic Delchambre <ldelchambre@uliege.be>
"""
import unittest
from gaiagravlensxpy import XpMeanSpectrumReader
from os.path import abspath, dirname

class TestXpMeanSpectrumReader(unittest.TestCase):
    """
    Unit test of the XpMeanSpectrumReader class
    """
    # Unit test setup
    def setUp(self):
        # Test data path
        self.data_path = abspath(dirname(__file__)) + '/data/'
        self.file_names = [
            "test.xml",       # Data in VOTable format
            "test.csv",       # Data in CSV format
            "test.ecsv",      # Data in ECSV format
            "test_plain.xml", # Data in plain VOTable format
            "test.fits"       # Data in FITS format
            ]
    
    # Test the reading of the Datalink files in all possible formats
    def test_read_file_format(self):
        # Browse all file formats
        for file_name in self.file_names:
            # Browse all spectra
            for s in XpMeanSpectrumReader.from_file(self.data_path+file_name):
                self.assertIsNotNone(s, "Can't read spectra from file "+file_name)

# Run the unit test, then download and plot two mean spectra
if __name__ == '__main__':
    import matplotlib.pyplot as plt
    
    # Run the unit test
    unittest.main()
    
    print("test")

    # The plot directory
    plot_path = abspath(dirname(__file__)) + "/plots/"
    
    # The set of GravLens source_id to recover
    source_ids = [3361094861571960769, 3361094861571960771]
    
    # Retrieve the spectra from the Gaia archive
    specs = XpMeanSpectrumReader.from_source_ids(source_ids, login=True)
        
    # Plot all spectra
    for s in specs:
        fig = s.plot(wavelengtSpace=False)
        fig.savefig(plot_path + str(s.sourceId) + '.png', format='png', bbox_inches='tight')
        plt.close(fig)
