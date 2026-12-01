# (C) Copyright Ludovic Delchambre, STAR institute, University of Liège, Belgium, 2026
#
# This file is subject to the terms and conditions defined in LICENSE.txt,
# which is a part of this source code package. No part of the package,
# including this file, may be copied, modified, propagated or distributed except
# according to the terms contained in the file LICENSE.txt

"""
Unit test of the basis function used in GravLens.

@author: Ludovic Delchambre <ldelchambre@uliege.be>
"""
import unittest
import numpy as np
from scipy.integrate import trapezoid
from gaiagravlensxpy import GravLensBasisFunctions


class TestGravLensBasisFunctions(unittest.TestCase):
    """
    Unit test of the GravLensBasisFunctions class.
    """
    
    # Unit test setup
    def setUp(self):
        # Get the set of coefficients and associated basis functions
        self.c = [
            0.0074428802341369, 0.4685961734416666, 0.7753219236606679,
            0.9512113457501820, 0.3699295460504333, 0.8699975142080308,
            0.9482773867015699, 0.8546634913779540, 0.5118532741304231,
            0.1932892507948218, 0.9451980523889450, 0.7566087160840589,
            0.5192731618316961, 0.5976791752609908, 0.7282605995231853,
            0.2765574731796849, 0.3896315736730592, 0.2819984360469974,
            0.5534654106823279, 0.9874161139407652, 0.4643103876193836,
            0.4115695993922616, 0.2796780106823393, 0.1172280647355248,
            0.5582208904801884, 0.3714138807702858, 0.3896926682443081,
            0.5614469075948183, 0.6173857606001436, 0.5716107025978631,
            0.9691432348664583, 0.2259452091065529, 0.584997483220286,
            0.9185730788029989, 0.2559483786700805, 0.055225824571841,
            0.3892092281749123, 0.9923766051188180, 0.536760193257807,
            0.5276613211232967, 0.1929331342835353, 0.7290895599869713,
            0.4962691216918886, 0.8277073944464961, 0.5252396730015295,
            0.7046975283522114, 0.1347438226252143, 0.2735805596910247,
            0.6473313714053717, 0.2145763657972459, 0.8518306832683906,
            0.8797792571615151, 0.8798141927572335, 0.332448579775348,
            0.2126633491284096, 0.4208872512748686, 0.2777899279625731,
            0.3828075521193608, 0.6944354286984273, 0.4789510309710433,
            0.8926358755750149, 0.0880043018026515, 0.6274028941139037
            ]
        self.bf = GravLensBasisFunctions(self.c)
    
    # Test the values of the basis functions
    def test_basis_function(self):
        x = np.linspace(-3, 63, 64)
        y = self.bf(x)
        yexpected = np.array( [
            0.0000000000000000, 0.0014341614185940, 0.1073454740846002,
            0.4961424246324999, 0.7963843684128677, 0.7594292701374993,
            0.5768461551337781, 0.8742006906371759, 0.9035223555506928,
            0.7003133801146737, 0.3800017903375730, 0.5838829120730260,
            0.8235779031341064, 0.6217215146557522, 0.5760694229718731,
            0.6557873036022821, 0.4244280111673505, 0.3492297956435969,
            0.3370562880744044, 0.5477227886788333, 0.8289644975974662,
            0.5427045439684268, 0.3938929247000741, 0.2605213799357524,
            0.2432570878739296, 0.4673664022798840, 0.3912289514075681,
            0.4476369836631128, 0.5737460499436980, 0.6000107758242501,
            0.7408019825645630, 0.6077517034539155, 0.4332467303804108,
            0.7442978773695251, 0.5174605284711346, 0.1513898228986930,
            0.3122137971790958, 0.7713235367092667, 0.6618046919319910,
            0.4950012890392039, 0.3322660732691050, 0.5928621200095235,
            0.5903122402001703, 0.7220475373582913, 0.6017113140998368,
            0.5449645369849982, 0.2241288777186727, 0.3780710405889829,
            0.4788604793362486, 0.4760732916274811, 0.8381294794876709,
            0.8717445270997046, 0.6137467438258246, 0.2852559010666621,
            0.3250263214706343, 0.3388761355720710, 0.3595362265785020,
            0.5741859905558526, 0.5754497309716591, 0.7068430863286743,
            0.3434240696086559, 0.4321965358269544, 0.1201843647059399, 0.
            ] )
        dymax = np.max( np.abs( y - yexpected ) )
        self.assertTrue( dymax < 1e-15, "Basis functions don't provide the expected value (maximal absolute difference of {})".format(dymax) )
        
    # Check that the straight evaluation of the basis function provides the
    # same result as the multiplication of the design function by the 
    # coefficients
    def test_design_matrix(self):
        x = np.linspace(-3, 63, 1024)
        y = self.bf(x)
        D = self.bf.get_design_matrix(x)
        yp = np.dot(D, self.c)
        dy = max( np.abs(y-yp) )
        self.assertTrue(dy <= 1e-15, "Strainght evaluation of the basis function "
                                    "does not provide the same result as the evaluation "
                                    "from the design matrix (difference: {})".format(dy))
        
    # Check that the basis function are normalised to have a sum of one
    def test_normalisation(self):
        x = np.linspace(-3, 63, 65536)
        y = self.bf(x)
        dcsum = np.abs( trapezoid(y, x) - np.sum(self.c) ) / np.sum(self.c)
        self.assertTrue(dcsum <= 1e-15, "Basis functions are not normalized to unity")

# Run the unit test and plot the basis functions associated to a random set of coefficients
if __name__ == '__main__':
    import matplotlib.pyplot as plt
    
    # Run the unit test
    unittest.main()
    
    # Plot the basis functions associated to a random set of coefficients
    c =  np.random.rand(GravLensBasisFunctions.get_ncoefficients())
    bf = GravLensBasisFunctions(c)
    x = np.linspace(-3, 63, 1024)
    D = bf.get_design_matrix(x)
    y = np.dot(D, c)
    h1 = plt.plot(x, D * c, 'r-')
    h2 = plt.plot(x, y, 'k-')
    plt.legend(handles=[h1[0],h2[0]], 
               labels=["Individual basis functions", "Combined basis functions"],
               loc='upper left')
    plt.xlabel("Pseudo-wavelength [pixel]")
    plt.ylabel("Flux [e-/s/pixel]")
    
