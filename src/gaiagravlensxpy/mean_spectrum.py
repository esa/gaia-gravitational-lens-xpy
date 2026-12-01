# (C) Copyright Ludovic Delchambre, STAR institute, University of Liège, Belgium, 2026
#
# This file is subject to the terms and conditions defined in LICENSE.txt,
# which is a part of this source code package. No part of the package,
# including this file, may be copied, modified, propagated or distributed except
# according to the terms contained in the file LICENSE.txt

"""
Internally-calibrated mean spectrum in BP or in RP.

Classes:
    - MeanSpectrum: Internally-calibrated mean spectrum in BP or in RP.

@author: Ludovic Delchambre <ldelchambre@uliege.be>
"""

import numpy as np
from astropy.table import Table
from astropy import units
from gaiagravlensxpy.basis_functions import GravLensBasisFunctions
from gaiagravlensxpy.dispersion_function import get_dispersion_function

class MeanSpectrum(object):
    """
    Internally-calibrated mean spectrum in BP or in RP.
    
    Attributes:
        - xp: str. Either 'bp' or 'rp'
        - nEpoch: int. The number of epoch spectra used to produce this mean spectrum.
        - chi2r: float. The reduced chi-square coming from the fit of the basis functions to the partially-calibrated epoch spectra.
        - dof: int. The degrees of freedom associated with the reduced chi-square.
        - snr: float. An estimate of the S/N of the internally-calibrated mean spectrum.
        - flags: int. Flags produced by the internal calibration process.
        - coefficients: Array of floats. The coefficients associated with the continuous basis functions.
        - coefficientErrors: Array of floats. Basis function coefficient errors.
        - coefficientCorrelationMatrix: Matrix. The correlation matrix on the coefficients.
        - transitIds: list(long). The transit identifiers of the epoch spectra contributing to this spectrum.
        - L: Matrix. The decomposed covariance matrix on the coefficients, cov(coefficients) = L @ L.T
        - flux: The integrated flux of this spectrum, in e-/s
        - fluxError: The uncertainty on the integrated flux, in e-/s.
    
    Methods:
        - sample_pseudo_wavelength: Sample this spectrum in pseudo-wavelength/pixel scale.
        - sample_wavelength: Sample this spectrum in wavelength scale.
    """
    def __init__(self, xp, nEpoch, chi2r, dof, snr, flags, coefficients, coefficientErrors, coefficientCorrelations, transitIds):
        """
        Build a MeanSpectrum instance, representing an internally-calibrated mean spectrum in BP or in RP.

        Parameters
        ----------
        xp : str
            The XP type ('bp' or 'rp').
        nEpoch : int
            The number of epoch spectra used to produce this mean spectrum.
        chi2r : float
            The reduced chi-square coming from the fit of the basis functions to the partially-calibrated epoch spectra.
        dof : int
            The degrees of freedom associated with the reduced chi-square.
        snr : float
            An estimate of the S/N of the internally-calibrated mean spectrum.
        flags : int
            Flags produced by the internal calibration process.
        coefficients : Array of floats
            The coefficients associated with the continuous basis functions.
        coefficientErrors : Array of floats
            Basis function coefficient errors.
        coefficientCorrelations : Array of floats
            Upper-triangular (non-zero, non-unity) part of the correlation matrix.
        transitIds : Array of longs.
            The transit identifiers of the epoch spectra contributing to this spectrum.
        """
        # Get the number of coefficients we have
        n = len(coefficients)
        
        # Perform some check on sizes
        if GravLensBasisFunctions.get_ncoefficients() != n:
            raise RuntimeError("Wrong number of coefficients provided ({} instead of {})".format(n, GravLensBasisFunctions.get_ncoefficients()))
        if len(coefficientErrors) != n:
            raise RuntimeError("coefficientCorrelations has a wrong size ({} instead of {})".format(len(coefficientErrors), n))
        if len(coefficientCorrelations) != n * (n-1) / 2:
            raise RuntimeError("coefficientCorrelations has a wrong size ({} instead of {})".format(len(coefficientCorrelations), n * (n-1) / 2))
        
        # Assign attributes that only need to be copied
        self.xp = xp
        self.nEpoch = nEpoch
        self.chi2r = chi2r
        self.dof = dof
        self.snr = snr
        self.flags = flags
        self.coefficients = np.array(coefficients)
        self.coefficientErrors = np.array(coefficientErrors)
        self.transitIds = transitIds
        
        # Set the correlation matrix
        L = np.zeros((n,n))
        L[np.tril_indices(n, k=-1)] = coefficientCorrelations
        self.coefficientCorrelationMatrix = L + np.identity(n) + L.T
        
        # Build the covariance matrix, C
        C = self.coefficientErrors[:, None] * self.coefficientCorrelationMatrix * self.coefficientErrors
        
        # Compute the decomposition of the covariance matrix, C = L * L.T
        U, d, _ = np.linalg.svd(C, full_matrices=True, compute_uv=True, hermitian=True)
        self.L = U * np.sqrt(d)
        
        # Compute the integrated flux and its uncertainty
        self.flux = np.sum(self.coefficients)
        self.fluxError = np.sqrt(np.sum(np.sum(self.L, axis=0)**2))
        
        # Set the basis and dispersion functions
        self.__basis_function = GravLensBasisFunctions(self.coefficients)
        self.__dispersion_function = get_dispersion_function(xp)
        
    def __str__(self):
        """
        Return the string representation of this MeanSpectrum.

        Returns
        -------
        str
            Either 'BP mean spectrum' or 'RP mean spectrum'.
        """
        return f'{self.xp.upper():s} mean spectrum'
    
    def __sample( self, x, S, error):
            """
            Sample this spectrum over the given pseudo-wavelength.

            Parameters
            ----------
            x : Array of float
                Array of pseudo-wavelengths [pixel].
            S : Array of float
                Array of scaling (usually ratios of pixel/nm)
            error : str or None, optional
                The kind or error to return. The default is None.
                Possible values are:
                    -  None: Don't compute the error
                    - 'err': Return the uncertainty on the sampled flux
                    - 'cov': Return the full-covariance matrix on the sampled flux
                    -   'L': Return the Cholesky decomposition of the covariance matrix, C = L @ L.T

            Raises
            ------
            ValueError
                If error is not None, 'err', 'cov' or 'L'.

            Returns
            -------
            Array of float
                The sampled flux.
            Array of float or matrix.
                The array of uncertainties on the sampled flux if error=='err' or 
                the covariance matrix, C, if error=='cov' or the Cholesky decomposition
                of C = L @ L.T if error=='L'. Not present if error==None.

            """
            if error is None:
                return self.__basis_function(x)
            else:
                D = np.multiply(S, self.__basis_function.get_design_matrix(x))
                f = np.dot(D, self.coefficients)
                L = np.dot(D, self.L)
                if error == 'err':
                    ferr = np.sqrt(np.sum(L**2, axis=1))
                elif error == 'cov':
                    ferr = np.dot(L, L.T)
                elif error == 'L':
                    ferr = L
                else:
                    raise ValueError("Unknown value of the error parameter ({})".error)
                return f, ferr
        
    def sample_pseudo_wavelength(self, x, error=None):
        """
        Sample this spectrum over the given pseudo-wavelength.

        Parameters
        ----------
        x : Array of float
            Array of pseudo-wavelengths [pixel].
        error : str or None, optional
            The kind or error to return. The default is None.
            Possible values are:
                -  None: Don't compute the error
                - 'err': Return the uncertainty on the sampled flux
                - 'cov': Return the full-covariance matrix on the sampled flux
                -   'L': Return the Cholesky decomposition of the covariance matrix, C = L @ L.T

        Raises
        ------
        ValueError
            If error is not None, 'err', 'cov' or 'L'.

        Returns
        -------
        Array of float
            The sampled flux [e-/s/pixel].
        Array of float or matrix.
            The array of uncertainties on the sampled flux if error=='err' or 
            the covariance matrix, C, if error=='cov' or the Cholesky decomposition
            of C = L @ L.T if error=='L'. Not present if error==None.

        """
        return self.__sample(x, np.ones((len(x),1)), error)
    
    def sample_wavelength(self, l, error=None):
        """
        Sample this spectrum over the given wavelength.

        Parameters
        ----------
        l : Array of float
            Array of wavelengths [nm].
        error : str or None, optional
            The kind or error to return. The default is None.
            Possible values are:
                -  None: Don't compute the error
                - 'err': Return the uncertainty on the sampled flux
                - 'cov': Return the full-covariance matrix on the sampled flux
                -   'L': Return the Cholesky decomposition of the covariance matrix, C = L @ L.T

        Raises
        ------
        ValueError
            If error is not None, 'err', 'cov' or 'L'.

        Returns
        -------
        Array of float
            The sampled flux [e-/s/nm].
        Array of float or matrix.
            The array of uncertainties on the sampled flux if error=='err' or 
            the covariance matrix, C, if error=='cov' or the Cholesky decomposition
            of C = L @ L.T if error=='L'. Not present if error==None.

        """
        x = self.__dispersion_function.get_pseudo_wavelength(l)
        dxdl = self.__dispersion_function.get_pseudo_wavelength(l, diff=1)
        return self.__sample(x, np.abs(dxdl[:,np.newaxis]), error)
    
    def to_table(self,wavelengtSpace=False,x=None):
        """
        Sample this spectrum and return an astropy table.

        Parameters
        ----------
        wavelengtSpace : bool, optional
            Should we do the plot in wavelength space or in pseudo-wavelength
            (i.e. pixel) space. The default is False.
        x : Array of floats or None, optional. The spectra sampling to use:
              - If wavelengtSpace==True, then x must be an array of wavelengths
                in nm.
              - If wavelengtSpace==False, then x must be an array of pseudo-wavelengths
                in pixel.
              - If x==None, then x = [300, 1100] nm if wavelengtSpace==True or 
                x = [0, 0.1, 0.2, ..., 60] if wavelengtSpace==False
            The default is None.
        Returns
        -------
        t: An astropy table, where
            * t['flux'] are the sampled fluxes, either in unit of [e-/s/pixel] 
              if wavelengtSpace==False or in unit of [e-/s/nm] if 
              wavelengtSpace==False
            * t['flux_error'] are the uncertainties associated with t['flux'],
              with simular units
            and either
            
            * t['wavelength'] are the sample wavelengths in unit of [nm] if 
              wavelengtSpace==True
              
            or
            
            * t['pseudowavelength'] are the sample pseudo wavelengths in unit
              of [e-/s/pixel] if wavelengtSpace==False

        """
        # Get a default value of x=None
        if x is None:
            x = np.arange(300, 1101) if wavelengtSpace else np.arange(0, 60.1, 0.1)
        
        # Create the astropy table from the sampled spectrum
        if wavelengtSpace:
            # Sample the spectrum in wavelength
            f,ferr = self.sample_wavelength(x, error='err')
            # Create the astropy table
            t = Table([x, f, ferr], names=['wavelength', 'flux', 'flux_error'])
            # Set units
            t['wavelength'].unit  = units.nm
            t['flux'].unit        = units.electron/units.second/units.nm
            t['flux_error'].unit  = units.electron/units.second/units.nm
        else:
            # Sample the spectrum in pseudo-wavelength
            f,ferr = self.sample_pseudo_wavelength(x, error='err')
            # Create the astropy table
            t = Table([x, f, ferr], names=['pseudowavelength', 'flux', 'flux_error'])
            # Set units
            t['pseudowavelength'].unit  = units.pixel
            t['flux'].unit        = units.electron/units.second/units.pixel
            t['flux_error'].unit  = units.electron/units.second/units.pixel
        
        # Return the table
        return t
