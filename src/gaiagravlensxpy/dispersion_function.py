# (C) Copyright Ludovic Delchambre, STAR institute, University of Liège, Belgium, 2026
#
# This file is subject to the terms and conditions defined in LICENSE.txt,
# which is a part of this source code package. No part of the package,
# including this file, may be copied, modified, propagated or distributed except
# according to the terms contained in the file LICENSE.txt

"""
Dispersion functions and interpolation.

Classes:
    - DispersionFunction: The dispersion function to pass from pseudo-wavelengths to wavelengths and conversely.

Method:
    - get_dispersion_function: Get the BP or RP dispersion function.

@author: Ludovic Delchambre <ldelchambre@uliege.be>
"""

import numpy as np
from scipy.interpolate import CubicSpline
from gaiagravlensxpy.resources import resources_path

class _DispersionFunctionInterpolation(object):
    """
    The interpolation to use for the dispersion function.
    
    The interpolation part is computed from a natural cubic spline interpolation,
    while the extrapolation part (i.e. outside the end-points) is computed from
    a linear extrapolation of the end-points, using the value of the first order
    derivative at these end-points.
    """
    def __init__(self, x, y):
        """
        Constructor from (x, y) values.

        Parameters
        ----------
        x : Array of floats
            The x values.
        y : Array of floats
            The y values.
        """
        ix = np.argsort(x)
        self.__x2y = CubicSpline(x[ix], y[ix], bc_type='natural', extrapolate=False)
        self.__x0 = x[ix[0]]
        self.__y0 = y[ix[0]]
        self.__dydx0 = self.__x2y(x[ix[0]], nu=1)
        self.__xn = x[ix[-1]]
        self.__yn = y[ix[-1]]
        self.__dydxn = self.__x2y(x[ix[-1]], nu=1)
        
    def __call__(self, x, nu=0):
        """
        Evaluate the interpolation at the given x values.

        Parameters
        ----------
        x : Array of floats
            The x values.
        nu : int
            The derivative order. Default is 0.

        Returns
        -------
        y : Array of floats
            The interpolated y values.

        """
        x = np.asarray(x, dtype=np.float64)
        y = np.zeros_like(x)
        xlow = x <= self.__x0
        xhigh = self.__xn <= x
        x_in_range = np.bitwise_and( ~xlow, ~xhigh )
        y[x_in_range] = self.__x2y(x[x_in_range], nu=nu)
        if nu==0:
            y[xlow] = ( x[xlow] - self.__x0 ) * self.__dydx0 + self.__y0
            y[xhigh] = ( x[xhigh] - self.__xn ) * self.__dydxn + self.__yn
        elif nu==1:
            y[xlow] = self.__dydx0
            y[xhigh] = self.__dydxn
        else:
            y[xlow] = 0
            y[xhigh] = 0
        return y        

class DispersionFunction(object):
    """
    The dispersion function to pass from pseudo-wavelengths to wavelengths and
    conversely.
    """
    def __init__(self, x, l):
        """
        Constructor from pseudo-wavelength and wavelength values.

        Parameters
        ----------
        x : Array of floats
            Array of pseudo-wavelengths [pixel]
        l : Array of floats
            Array of wavelengths [nm]
        """
        self.__x2l = _DispersionFunctionInterpolation(x, l)
        self.__l2x = _DispersionFunctionInterpolation(l, x)
        
    def get_pseudo_wavelength(self, l, diff=0):
        """
        Get pseudo-wavelength values from wavelength values.

        Parameters
        ----------
        l : Array of floats
            Array of wavelengths [nm].
        
        diff : int
            The derivative order. Default is 0.
        Returns
        -------
        x : Array of floats
            Array of pseudo-wavelengths [pixel]

        """
        return self.__l2x(l, diff)

    def get_wavelength(self, x, diff=0):
        """
        Get wavelength values from pseudo-wavelength values.

        Parameters
        ----------
        x : Array of floats
            Array of pseudo-wavelengths [pixel]
        diff : int
            The derivative order. Default is 0.
        Returns
        -------
        l : Array of floats
            Array of wavelengths [nm].

        """
        return self.__x2l(x, diff)
    
def __load_dispersion_function(input_path):
    """
    Load a dispersion function from an input CSV file.    

    Parameters
    ----------
    input_path : str
        The file input path.

    Returns
    -------
    DispersionFunction
        The input dispersion function..

    """
    d = np.loadtxt(input_path, delimiter=',', skiprows=1, usecols=(0,1))
    return DispersionFunction(d[:,1],d[:,0])

# A dictionnary containin the BP and RP dispersion functions
__DISPERSION_FUNCTIONS = {
    'bp' : __load_dispersion_function(resources_path+"XpMcMcBP-R18HR-L7_3-D3_v461z-DIOPS-1625_mean_Dispersion.csv"),
    'rp' : __load_dispersion_function(resources_path+"XpMcMcRP-R19HR-L7_3-D3_v198u-DIOPS-1625-NOOPT_mean_Dispersion.csv")
    }

def get_dispersion_function(xp):
    """
    Get the BP or RP dispersion functions.

    Parameters
    ----------
    xp : str
        The XP type (either 'bp' or 'rp')

    Returns
    -------
    DispersionFunction
        The BP or RP dispersion function.

    """
    return __DISPERSION_FUNCTIONS[xp]
