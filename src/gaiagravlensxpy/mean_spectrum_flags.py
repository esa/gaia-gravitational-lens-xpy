# (C) Copyright Ludovic Delchambre, STAR institute, University of Liège, Belgium, 2026
#
# This file is subject to the terms and conditions defined in LICENSE.txt,
# which is a part of this source code package. No part of the package,
# including this file, may be copied, modified, propagated or distributed except
# according to the terms contained in the file LICENSE.txt

"""
Management of internally-calibrated spectrum flags from GravLens.

Classes:
    - Flag: Internally-calibrated spectrum flag from GravLens

@author: Ludovic Delchambre <ldelchambre@uliege.be>
"""

class Flag(object):
    """
    Internally-calibrated spectrum flag from GravLens
    """
    def __init__(self, bit, name, description):
        """
        Build a Flag instance, representing an internally-calibrated spectrum flag from GravLens

        Parameters
        ----------
        bit : int
            The bit index, starting from zero. The flag value is given by 2**bit.
        name : str
            The short name of this flag.
        description : str
            The flag description.
        """
        self.bit = bit
        self.value = 2**bit
        self.name = name
        self.description = description
    
    def __str__(self):
        """
        Return the string representation of this flag.

        Returns
        -------
        str
            The short name of this flag.

        """
        return self.name
    
    def get_all_flags():
        """
        Get a dictionnary containing all the internally-calibrated spectrum flags from GravLens.

        Returns
        -------
        dict(int, Flag)
            A dictionnary associating the bit index to the corresponding Flag instance.

        """
        flags = {
            0  : Flag(0,  'EPOCH_ALL_MASKED',     'Some epoch spectra have all samples masked.'),
            1  : Flag(1,  'EPOCH_NEGATIVE_FLUX',  'Some epoch spectra  have negative integrated flux.'),
            2  : Flag(2,  'EPOCH_MANY_OUTLIERS',  'Some epoch spectra have more than 10% of rejected samples.'),
            3  : Flag(3,  'EPOCH_LARGE_NOISE',    'Some epoch spectra have mean value of the noise that is larger than 2.'),
            4  : Flag(4,  'EPOCH_NEGATIVE_NOISE', 'Some epoch spectra have negative noise estimation.'),
            5  : Flag(5,  'EPOCH_LARGE_MSE',      'Some epoch spectra have mean square error that is larger than 2.'),
            6  : Flag(6,  'LARGE_SCORE',          'Reduced chi-squared is larger than 2.'),
            7  : Flag(7,  'UNDERCONSTRAINED',     'Degree of freedom < 0.'),
            8  : Flag(8,  'MANY_OUTLIERS',        'More than 10% of the samples were rejected during the fit.'),
            9  : Flag(9,  'LOW_NEPOCH',           'This spectrum is based on less than 5 epoch transits.'),
            10 : Flag(10, 'LOW_SNR',              'This spectrum has a S/N less than 2.'),
            11 : Flag(11, 'NEGATIVE_TOTAL_FLUX',  'This spectrum has a negative total flux.'),
            12 : Flag(12, 'NOT_CONVERGED',        'The internal calibration procedure did not converged.'),
        }
        return flags
    
    def get_flags(flags):
        """
        Get the flags contained in the given integer value.

        Parameters
        ----------
        flags : int
            Integer containing the binary or combination of the GravLens flag values.

        Returns
        -------
        l : list of Flag
            The list of Flag contained in the integer value.

        """
        l = list()
        all_flags = Flag.get_all_flags()
        for bit in all_flags.keys():
            if (flags & 2**bit) != 0:
                l.append(all_flags[bit])
        return l
    
    def flags_to_str(flags, sep=' | '):
        """
        Get a string representation of all the flags contained in flags.

        Parameters
        ----------
        flags : int
            Integer containing the binary or combination of the GravLens flag values.
        sep : str, optional
            The separator to use between the flag values. The default is ' | '.

        Returns
        -------
        str
            String concatenation of the flag name, separated by sep, or 'NONE' if flags==0.

        """
        nBitSet = 0
        all_flags = Flag.get_all_flags()
        for bit in all_flags.keys():
            if (flags & 2**bit) != 0:
                if nBitSet == 0:
                    flagsStr = all_flags[bit].name
                else:
                    flagsStr = flagsStr + sep + all_flags[bit].name
                nBitSet = nBitSet + 1
        if nBitSet == 0:
            return 'NONE'
        return flagsStr
