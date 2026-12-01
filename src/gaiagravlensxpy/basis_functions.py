# (C) Copyright Ludovic Delchambre, STAR institute, University of Liège, Belgium, 2026
#
# This file is subject to the terms and conditions defined in LICENSE.txt,
# which is a part of this source code package. No part of the package,
# including this file, may be copied, modified, propagated or distributed except
# according to the terms contained in the file LICENSE.txt

"""
Basis function used in GravLens.

Classes:
    - GravLensBasisFunctions: Basis functions used in GravLens

@author: Ludovic Delchambre <ldelchambre@uliege.be>
"""

import numpy as np
from scipy.interpolate import BSpline

class GravLensBasisFunctions(object):
    """
    Basis functions used in GravLens: Cardinal B-Spline of degree 3.
    """
    
    def get_ncoefficients():
        """
        Get the number of coefficients used by the basis functions.

        Returns
        -------
        int
            The number of coefficients.

        """
        return 63
    
    def __init__(self, c):
        """
        Constructor from coefficients.

        Parameters
        ----------
        c : Array of floats
            The array of coefficients.
        """
        
        order = 4 # The B-spline order (order = degree + 1)
        # We have to pad c because the extrapolation in the scipy B-spline
        # is incorrect: it should be zero outside x = [-3, 63], but it takes
        # negative values instead.
        cpad = np.pad(c, order, 'constant', constant_values=0)
        tpad = np.arange(-3 - order, 63 + order + 1, 1)
        self.__basis = BSpline(tpad, cpad, order - 1, extrapolate=True)
    
    def __call__(self, x):
        """
        Evaluate this basis function at pseudo-wavelengts x.

        Parameters
        ----------
        x : Array of floats
            The array of pseudo-wavelengths [pixel]
        """
        return self.__basis(x)
    
    def get_design_matrix(self, x):        
        """
        Get the design matrix associated with this basis function.

        Parameters
        ----------
        x : Array of floats
            The array of pseudo-wavelengths [pixel]

        Returns
        -------
        Matrix
            The design matrix.

        """
        order = self.__basis.k + 1
        Dpad = BSpline.design_matrix(x, self.__basis.t, order - 1, extrapolate=True).toarray()
        return Dpad[:,order:-order]
