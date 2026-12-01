# (C) Copyright Ludovic Delchambre, STAR institute, University of Liège, Belgium, 2026
#
# This file is subject to the terms and conditions defined in LICENSE.txt,
# which is a part of this source code package. No part of the package,
# including this file, may be copied, modified, propagated or distributed except
# according to the terms contained in the file LICENSE.txt

"""
Module to manipulate Gaia DR4 BP/RP internally-calibrated spectra from GravLens.

Classes:
    - XpMeanSpectrum: BP/RP internally-calibrated spectra from GravLens.
    - XpMeanSpectrumReader: Utility class to read XpMeanSpectrum.

@author: Ludovic Delchambre <ldelchambre@uliege.be>
"""
import numpy as np
from astropy.table import Table
from gaiagravlensxpy.mean_spectrum import MeanSpectrum


class XpMeanSpectrum(object):
    """
    Class representing BP/RP internally-calibrated spectra from GravLens.
    
    Attributes:
        - solutionId: long
        - sourceId: long
        - bpSpec: MeanSpectrum or None
        - rpSpec: MeanSpectrum or None
    """
    def __init__(self, solutionId, sourceId, bpSpec, rpSpec):
        """
        Constructor.

        Parameters
        ----------
        solutionId : long
            The solution identifier.
        sourceId : long
            The source identifier of the component
        bpSpec : MeanSpectrum
            The BP spectrum.
        rpSpec : MeanSpectrum
            The RP spectrum.
        """
        self.solutionId = solutionId
        self.sourceId = sourceId
        self.bpSpec = bpSpec
        self.rpSpec = rpSpec
    
    def _get_legend(spec):
        """
        Get a string representation of a BP or RP spectrum to use in legends.

        Parameters
        ----------
        spec : MeanSpectrum
            The BP or RP spectrum to use.

        Returns
        -------
        str
            A string representation of the spectrum.

        """
        s = u"{}\n".format(spec.xp.upper())
        s = s + u"Nepoch={}\n".format(spec.nEpoch);
        s = s + u"Flux={:.3f}\u00B1{:.3f} [e-/s]\n".format(spec.flux, spec.fluxError)
        s = s + u"S/N={:.3f}\n".format(spec.snr)
        s = s + u"Chi2r={:.3f}/{}\n".format(spec.chi2r, spec.dof)
        s = s + u"Flags={}\n".format(hex(spec.flags))
        return s
    
    def __str__(self):
        """
        Return the string representation of this XpMeanSpectrum.

        Returns
        -------
        str
            A short description of this XpMeanSpectrum.
        """
        return f'GravLens XP spectrum of component with source_id={self.sourceId:d}'
    
    def plot(self,wavelengtSpace=False,x=None):
        """
        Plot the BP/RP spectra.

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
        fig : matplotlib.figure.Figure
            The figure object.
        """
        import matplotlib.pyplot as plt
        
        # Check that we have at least a BP or a RP spectrum
        if self.bpSpec is None and self.rpSpec is None:
            return None
        
        # Get a default value of x if None
        if x is None:
            x = np.arange(300, 1101) if wavelengtSpace else np.arange(0, 60.1, 0.1)
        
        # Initialize the figure and title
        fig = plt.figure(figsize=(10.24, 7.68), dpi=100)
        plt.title("BP/RP spectra of component with source_id={}".format(self.sourceId), fontweight='bold')
        plt.xlabel("Wavelength [nm]" if wavelengtSpace else "Pseudo-wavelength [pixel]")
        plt.ylabel("Flux [e-/s/nm]" if wavelengtSpace else "Flux [e-/s/pixel]")
        plt.xlim((300,1100) if wavelengtSpace else (0,60))
        plt.grid(axis='both')
        
        # Plot the BP spectrum if present
        if self.bpSpec is not None:
            if wavelengtSpace:
                fbp,fbperr = self.bpSpec.sample_wavelength(x, error='err')
            else:
                fbp,fbperr = self.bpSpec.sample_pseudo_wavelength(x, error='err')
            plt.fill_between(x, fbp-fbperr, fbp+fbperr, alpha=0.15, linewidth=0, color='blue')
            plt.plot(x, fbp, linewidth=2, color='blue')
            plt.text(0.01, 0.99, XpMeanSpectrum._get_legend(self.bpSpec), ha='left', va='top', color='blue', transform = fig.gca().transAxes)
        
        # Plot the RP spectrum if present
        if self.rpSpec is not None:
            if wavelengtSpace:
                frp,frperr = self.rpSpec.sample_wavelength(x, error='err')
            else:
                frp,frperr = self.rpSpec.sample_pseudo_wavelength(x, error='err')
            plt.fill_between(x, frp-frperr, frp+frperr, alpha=0.15, linewidth=0, color='red')
            plt.plot(x, frp, linewidth=2, color='red')
            plt.text(0.99, 0.99, XpMeanSpectrum._get_legend(self.rpSpec), ha='right', va='top', color='red', transform = fig.gca().transAxes)

        return fig
        

class XpMeanSpectrumReader(object):
    """
    Utility class to read XpMeanSpectrum.
    """
    
    def _to_array_of_floats(f, dtype):
        """
        Convert f to an array of floats if it is a string.

        Parameters
        ----------
        f : Array of floats or string
            The field to convert.
        dtype : data-type,
            The destination type.

        Returns
        -------
        An array of floats.

        """
        if isinstance(f, str):
            start = f.find("(")
            end = f.rfind(")")
            if start < 0 or end < 0:
                raise ValueError("Can not convert the strinf \"{f:}\" to a numpy array")
            return np.fromstring(f[start + 1:end], sep=',', dtype=dtype)
        return np.array(f, dtype=dtype)
    
    def _get_value(v, converter=lambda x : x, default_value=None):
        """
        Get a value that is potentially masked

        Parameters
        ----------
        v : object or masked array
            The input value.
        converter : function, optional
            The function to call to convert v. The default is lambda x : x.
        default_value : same as v, optional
            The default value to return if any(v.mask)==True. The default is None.

        Returns
        -------
        object
            The value of v if v is unmasked, v.data if v is masked and any(mask)=False
            or default_value if v is masked and any(mask)=True.

        """
        if np.ma.isMaskedArray(v):
            if np.any(v.mask):
                return default_value
            return converter(v.data)
        return converter(v)
        
    
    def _get_spectrum(xp, r):
        """
        Get a MeanSpectrum from the given astroquery row.

        Parameters
        ----------
        xp : str
            Either 'bp' or 'rp'
        r : astropy.table.Table
            An astroquery row.

        Returns
        -------
        MeanSpectrum
            The BP or RP spectrum contained in r.

        """
        # Convert string and arrays to arrays of floats64 and int64, respectively
        to_array_of_float64=lambda x : XpMeanSpectrumReader._to_array_of_floats(x, np.float64)
        to_array_of_int64=lambda x : XpMeanSpectrumReader._to_array_of_floats(x, np.int64)
        
        # Get all fields
        nEpoch = XpMeanSpectrumReader._get_value(r[xp+'_n_epoch'])
        chi2r = XpMeanSpectrumReader._get_value(r[xp+'_chi2r'], default_value=np.nan)
        dof = XpMeanSpectrumReader._get_value(r[xp+'_dof'])
        snr = XpMeanSpectrumReader._get_value(r[xp+'_snr'], default_value=np.nan)
        flags = XpMeanSpectrumReader._get_value(r[xp+'_flags'])
        coefficients = XpMeanSpectrumReader._get_value(r[xp+'_coefficients'], converter=to_array_of_float64, default_value=[])
        coefficientErrors = XpMeanSpectrumReader._get_value(r[xp+'_coefficient_errors'], converter=to_array_of_float64, default_value=[])
        coefficientCorrelations = XpMeanSpectrumReader._get_value(r[xp+'_coefficient_correlations'], converter=to_array_of_float64, default_value=[])
        transitIds = XpMeanSpectrumReader._get_value(r[xp+'_transit_ids'], converter=to_array_of_int64)
        
        # If no coefficient, no coefficientError or no coefficientCorrelation
        # is present, return None
        if len(coefficients)==0 or len(coefficientErrors)==0 or len(coefficientCorrelations)==0:
            return None
        
        return MeanSpectrum(xp, nEpoch, chi2r, dof, snr, flags, coefficients, coefficientErrors, coefficientCorrelations, transitIds)
    
    def from_table(t):
        """
        Read all XpMeanSpectrum contained in the provided astropy table.

        Parameters
        ----------
        t : astropy.table.Table
            The input astropy table.

        Returns
        -------
        spectra : list(XpMeanSpectrum)
            A list of XpMeanSpectrum.

        """
        spectra = list()
        for r in t:
            solutionId = XpMeanSpectrumReader._get_value(r['solution_id'])
            sourceId = XpMeanSpectrumReader._get_value(r['source_id'])
            bpSpec = XpMeanSpectrumReader._get_spectrum('bp', r)
            rpSpec = XpMeanSpectrumReader._get_spectrum('rp', r)
            if bpSpec is not None or rpSpec is not None:
                spectra.append(XpMeanSpectrum(solutionId, sourceId, bpSpec, rpSpec))
        return spectra
    
    def from_file(input_path):
        """
        Read all XpMeanSpectrum contained in the input file. Supported input format are:
            - CSV, ECS, VOTABLE and FITS

        Parameters
        ----------
        input_path : str
            The path to the input file.

        Returns
        -------
        spectra : list(XpMeanSpectrum)
            A list of XpMeanSpectrum.

        """
        return XpMeanSpectrumReader.from_table(Table.read(input_path))
    
    def from_source_ids(source_ids, login=False, server='https://gea.esac.esa.int/', 
                        data_release='Gaia DR4'):
        """
        Read all XpMeanSpectrum associated to the provided set of source_id's.
        
        Mean spectra are recovered from the Gaia archive server.

        Parameters
        ----------
        source_ids : list(long)
            A list of source_id (max 5000)
        login : bool, optional
            Should we log in to the Gaia archive server or do we connect it as an anonymous user? The default is True.
        server : str, optional
            The data server to use. The default is 'https://gea.esac.esa.int/'.
        data_release : str, optional
            The data release to use. The default is 'Gaia DR4'.

        Returns
        -------
        spectra : list(XpMeanSpectrum)
            A list of XpMeanSpectrum.
        """
        from astroquery.gaia import GaiaClass
        Gaia = GaiaClass(gaia_tap_server=server, 
                         gaia_data_server=server, 
                         verbose=False)
        if login:
            Gaia.login()
        d = Gaia.load_data(ids=source_ids, 
                           data_release=data_release, 
                           data_structure='RAW',
                           retrieval_type='MEAN_SPECTRUM_XP_GRAVLENS',
                           linking_parameter='SOURCE_ID',
                           verbose=False)
        l = list()
        for te in d.values():
            for t in te:
                l = l + XpMeanSpectrumReader.from_table(t.to_table())
        return l
