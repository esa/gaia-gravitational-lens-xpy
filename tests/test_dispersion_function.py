# (C) Copyright Ludovic Delchambre, STAR institute, University of Liège, Belgium, 2026
#
# This file is subject to the terms and conditions defined in LICENSE.txt,
# which is a part of this source code package. No part of the package,
# including this file, may be copied, modified, propagated or distributed except
# according to the terms contained in the file LICENSE.txt

"""
Unit test of the dispersion functions used in GravLens.

@author: Ludovic Delchambre <ldelchambre@uliege.be>
"""
import unittest
import numpy as np
from gaiagravlensxpy import get_dispersion_function

class TestDispersionFunction(unittest.TestCase):
    """
    Unit test of the DispersionFunction class.
    """
    
    # Unit test setup
    def setUp(self):
        self.x = np.arange(0, 60)
    
    # Test the BP dispersion function in wavelengths
    def test_bp_wavelength_dispersion_function(self):
        l = get_dispersion_function('bp').get_wavelength(self.x)
        lexpected = [
            1332.5259001151539451, 1271.5495956543304601, 1210.5732911935067477,
            1150.3542512441629242, 1092.5765911365124339, 1037.4033219134976207,
             984.9693853149956340,  935.4417131361435622,  888.9686366784885649,
             845.6609150853363417,  805.5686117462674929,  768.6709136256720285,
             734.8640553043816226,  703.9852441076667446,  675.8223120143960614,
             650.1397761976968468,  626.6999188581178259,  605.2687673846372718,
             585.6293408142363432,  567.5845028444347236,  550.9552784582472214,
             535.5902005405110913,  521.3505492926312854,  508.1162407514190704,
             495.7854733078419258,  484.2680754583636826,  473.4835387053060458,
             463.3642112648919920,  453.8504194431581595,  444.8876644619064109,
             436.4299656450148746,  428.4360796931164828,  420.8688558075146489,
             413.6943984276146580,  406.8844688658490441,  400.4115977782190612,
             394.2510381847143890,  388.3826831460514768,  382.7848986048325060,
             377.4401235619045565,  372.3316618703795484,  367.4443352562764744,
             362.7638070369276306,  358.2768892089069368,  353.9717420922424367,
             349.8369460063697716,  345.8626857869571722,  342.0386443061656792,
             338.3558264236363584,  334.8063353384246170,  331.3824275654351936,
             328.0763305547617961,  324.8815015076826853,  321.7912381506494057,
             318.8002037858780113,  315.9020729911952117,  313.0921303395144832,
             310.3649825832528109,  307.7162506497660956,  305.1415710540505302
            ]
        dlmax = np.max( np.abs( l - lexpected ) )
        self.assertTrue( dlmax < 1e-15, "BP dispersion function doesn't provide the expected value in wavelengths (maximal absolute difference of {})".format(dlmax) )
        
    # Test the RP dispersion function in wavelengths
    def test_rp_wavelength_dispersion_function(self):
        l = get_dispersion_function('rp').get_wavelength(self.x)
        lexpected = [
             560.6229934949931248,  565.9695454009705600,  571.3134962167982849,
             576.7205212339453055,  582.2242655130621642,  587.8301735709571858,
             593.5448517077295492,  599.3737520593158479,  605.3233566834048816,
             611.3996596200120166,  617.6093004358392591,  623.9589001778932698,
             630.4546032968487452,  637.1035725749566154,  643.9118150195611179,
             650.8876834934906128,  658.0369237398090263,  665.3673728183127878,
             672.8857232368708310,  680.5995497169391228,  688.5151541383692120,
             696.6407714453217750,  704.9822465794122763,  713.5465008972372516,
             722.3401051263240333,  731.3691941627635060,  740.6390400383020278,
             750.1561689059884657,  759.9248111542192419,  769.9502615690836365,
             780.2341436535583625,  790.7810405094434145,  801.5927655868675856,
             812.6712431869389093,  824.0172253575917694,  835.6308544995205239,
             847.5106260718354179,  859.6563653222066250,  872.0639648647461399,
             884.7312370804719421,  897.6556406862439417,  910.8323574582419724,
             924.2559684310344892,  937.9227418500632893,  951.8262973061092680,
             965.9615059663677812,  980.3241735358352571,  994.9059299497428128,
            1009.7048654678316097, 1024.7130704065525606, 1039.9249520738769661,
            1055.3366341234855099, 1070.9450651333168025, 1086.7439576346678223,
            1102.7299522450537097, 1118.8992099144090844, 1135.2482507070765223,
            1151.7770425046185210, 1168.4797170604981602, 1185.3582611095741868
            ]
        dlmax = np.max( np.abs( l - lexpected ) )
        self.assertTrue( dlmax < 1e-15, "RP dispersion function doesn't provide the expected value in wavelengths (maximal absolute difference of {})".format(dlmax) )
        
    # Test the BP dispersion function in pseudo-wavelengths
    def test_bp_pseudowavelength_dispersion_function(self):
        bpd = get_dispersion_function('bp')
        xp = bpd.get_pseudo_wavelength(bpd.get_wavelength(self.x))
        dxmax = np.max( np.abs( xp - self.x ) )
        self.assertTrue( dxmax < 1e-6, "BP dispersion function doesn't provide the expected value in pseudo-wavelengths (maximal absolute difference of {})".format(dxmax) )
        
    # Test the RP dispersion function in pseudo-wavelengths
    def test_rp_pseudowavelength_dispersion_function(self):
        rpd = get_dispersion_function('rp')
        xp = rpd.get_pseudo_wavelength(rpd.get_wavelength(self.x))
        dxmax = np.max( np.abs( xp - self.x ) )
        self.assertTrue( dxmax < 1e-6, "RP dispersion function doesn't provide the expected value in pseudo-wavelengths (maximal absolute difference of {})".format(dxmax) )

# Run the unit test and plot the BP/RP dispersion functions
if __name__ == '__main__':
    import matplotlib.pyplot as plt
    
    # Run the unit test
    unittest.main()
    
    # Plot the BP/RP dispersion functions
    x = np.arange(0, 60)
    bpDisp = get_dispersion_function('bp')
    rpDisp = get_dispersion_function('rp')
    lbp = bpDisp.get_wavelength(x)
    lrp = rpDisp.get_wavelength(x)
    plt.plot(x, lbp, 'b-', label="BP")
    plt.plot(x, lrp, 'r-', label="RP")
    plt.xlabel("Pseudo-wavelength [pixel]")
    plt.ylabel("Wavelength [nm]")
    plt.title("BP/RP dispersion functions")
    plt.legend()
