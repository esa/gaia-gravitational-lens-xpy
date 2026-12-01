# GaiaGravLensXPy 0.1.1

<!--
Note Remarkable is failing to reproduced styled PDF file. We instead have to export it into a styled HTML file, then use the command
wkhtmltopdf --enable-local-file-access README.html README.pdf
-->

[//]: # (Copyright &#40;c&#41; Ludovic Delchambre, STAR institute, University of Liège, Belgium, 2026)
[//]: # ()
[//]: # (This file is subject to the terms and conditions defined in file 'LICENSE.txt', which)
[//]: # (is part of this source code package. No part of the package, including)
[//]: # (this file, may be copied, modified, propagated, or distributed except according to)
[//]: # (the terms contained in the file ‘LICENSE.txt’.)
[![License: ESA permissive](https://img.shields.io/badge/ESA%20Public%20License-Permissive-blue.svg)](https://github.com/esa/gaia-gravitational-lens-xpy/blob/main/LICENSE.txt)

**GaiaGravLensXPy** is a simple tool to download, extract fields, plot and sample **GravLens BP/RP mean spectra** of sources found around known and candidate quasars in *Gaia* DR4.

> ⚠️ **This tool is not designed to process the official mean BP/RP spectra** that must instead be processed through the [GaiaXPy](https://gaia-dpci.github.io/GaiaXPy-website/) tool.

The **GravLens BP/RP mean spectra** differ from the official mean spectra by the different set of epoch BP/RP spectra used to build them (GravLens uses a dedicated clustering algorithm for that purpose); by a less stringent filtering of the epoch spectra so as to favor completeness; by the different set of basis functions used for their continuous representations; by the different algorithms used to built them and by the different data model they use.

The **GaiaGravLensXPy** software is designed to

  * Retrieve the GravLens BP and RP mean spectra from the *Gaia* archive
  * Access the fields contained in the GravLens BP/RP mean spectra 
  * Sample the GravLens spectra in wavelength or in pseudo-wavelength space
  * Plot the GravLens BP/RP mean spectra
  * Get the BP/RP dispersion functions used in *Gaia* DR4
  * Have an intuitive interpretation of the GravLens flags
  
**Reference:** 

* Galluccio, L., Delchambre, L., et al., Gaia Data Release 4: A catalogue of sources around quasars to search for strongly lensed quasars, 2026, A&A, In preparation.

##  Installation

In order to install GaiaGravLensXPy, we recommend to setup of a virtual Python environment so as to ensure that all the required dependencies are successfully fulfilled.

```bash
python3 -m venv your_virtual_environment
source your_virtual_environment/bin/activate
```

GaiaGravLensXPy can then be easily installed through the [Python Package index](https://pypi.org/) using the command

```bash
pip install GaiaGravLensXPy
```

The source code of GaiaGravLensXPy can alternatively be found on the GitHub repository [https://github.com/esa/gaia-gravitational-lens-xpy](https://github.com/esa/gaia-gravitational-lens-xpy). In this case you should be sure to have your `PYTHONPATH` environment variable set to the `src` directory of the GaiaGravLensXPy project before you start using the tool.

## Data acquisition

Once GaiaGravLensXPy is properly installed, we can manipulate the GravLens mean spectrum acquired from one of the following method:

  1. [Datalink](https://www.cosmos.esa.int/web/gaia-users/archive/datalink-products) download from the  [*Gaia* archive](https://gea.esac.esa.int/archive/)
  1. Programmatic download
 
### Datalink download from the *Gaia* archive
 
As the first of these method is presumably the most common one, we will give a step-by-step procedure to recover the GravLens BP/RP spectra of some source of interest using the [*Gaia* archive](https://gea.esac.esa.int/archive/). We should first note that the GravLens BP/RP spectra are all associated to GravLens components contained in the `gaiadr4.grav_lens_component` table. Those are easily identified as having an odd value of the `source_id` field.  In this example, we will download the GravLens BP/RP spectra of the three sources having the brightest G-band magnitude in this table. 

  * Go under the Search &#8594; Advanced (ADQL) panel of the [*Gaia* archive](https://gea.esac.esa.int/archive/) and type the following query:

```sql
SELECT TOP 3 source_id
FROM gaiadr4.grav_lens_component
WHERE  bp_flux is not null OR rp_flux is not null
ORDER BY g_mag
```
then type on the "Submit query" button. Note that the `bp_flux is not null OR rp_flux is not null` condition ensures us that all of the returned sources effectively have associated GravLens BP or RP mean spectra.

  * In the result panel, click on the "Search associated data in Datalink" icon: ![Datalink](docs/figures/datalink.png  "Datalink")
  * A "Gaia job Datalink" window will appear, where you can download all the Datalink products associated to the set of sources contained in the result panel.
  * Select the data format  and data structure (INDIVIDUAL or RAW) you want, then click on the download button associated with the *XP mean spectra GravLens* product: ![Download](docs/figures/download.png "Download").
  * A zip file will be downloaded that contains either a single file if you selected the RAW data structure or a set of files, each associated to a given component if you selected the INDIVIDUAL data structure. Unzip this file.
  * In this example, we assume that the data format was FITS and the data structure was INDIVIDUAL such that our zip file contains 3 distinct files: `MEAN_SPECTRUM_XP_GRAVLENS-Gaia DR4 3818329147093106497.fits`, `MEAN_SPECTRUM_XP_GRAVLENS-Gaia DR4 42768532716777153.fits` and `MEAN_SPECTRUM_XP_GRAVLENS-Gaia DR4 42768532716777155.fits`
  * Any of these files can be read using the `XpMeanSpectrumReader.from_file` method from the `GaiaGravLensXPy` package as follow

```python
from gaiagravlensxpy import XpMeanSpectrumReader

# Read the list of spectra from the named file
specs = XpMeanSpectrumReader.from_file("MEAN_SPECTRUM_XP_GRAVLENS-Gaia DR4_RC3 3818329147093106497.fits")

for spec in specs:
  pass # Do something with spec. See use cases for examples.
```
  
### Programmatic download

The data acquisition can alternatively be done through the [astroquery](https://astroquery.readthedocs.io/en/latest/) Python package, that is shipped along with the GaiaGravLensXPy package:

```python
from gaiagravlensxpy import XpMeanSpectrumReader
from astroquery.gaia import GaiaClass

# The source_ids to retrieve
source_ids=[42768532716777153,
            42768532716777155,
            3818329147093106497]

# New GaiaClass instance
Gaia = GaiaClass()

# Login to the Gaia archive server (optional)
Gaia.login()

# Get the data dictionnary
data_dict = Gaia.load_data(ids=source_ids,
                           data_structure='RAW',
                           retrieval_type='MEAN_SPECTRUM_XP_GRAVLENS',
                           linking_parameter='SOURCE_ID')

# Convert the data dictionnary into a list of GravLens mean spectra
specs = list()
for te in data_dict.values():
    for t in te:
        specs = specs + XpMeanSpectrumReader.from_table(t.to_table())
```

or using the conveniency method `XpMeanSpectrumReader.from_source_ids`

```python
from gaiagravlensxpy import XpMeanSpectrumReader

# The source_ids to retrieve
source_ids=[42768532716777153,
            42768532716777155,
            3818329147093106497]

# Get the GravLens mean spectra associated to the given set of source_ids
specs = XpMeanSpectrumReader.from_source_ids(source_ids, login=True)
```
  
## Use cases

We will now explore some of the basic functionnalities of GaiaGravLensXPy based on what we think are the most common use cases.

#### Accessing fields from the GravLens BP/RP mean spectra

All methods from the `XpMeanSpectrumReader` class return lists of `XpMeanSpectrum`, which is a class composed of four main attributes

  * **solutionId**: The solution identifier, for internal DPAC use and to examine the provenance of processed data products
  * **sourceId**: The unique source identifier for the component of the lens multiplet
  * **bpSpec**: The GravLens BP mean spectrum or `None` if no BP spectrum is present
  * **rpSpec**: The GravLens RP mean spectrum or `None` if no RP spectrum is present

If not `None`, **bpSpec** and **rpSpec** are of type `MeanSpectrum` and contain the attributes

  * **xp**: Either 'bp' or 'rp'
  * **nEpoch**: The number of epoch spectra used to produce this mean spectrum.
  * **chi2r**: The reduced chi-square coming from the fit of the basis functions to the partially-calibrated epoch spectra.
  * **dof**: The degrees of freedom associated with the reduced chi-square.
  * **snr**: An estimate of the S/N of the internally-calibrated mean spectrum.
  * **flags**: Flags produced by the internal calibration process (see the [Binary flags](#gravlens-binary-flags) use case)
  * **coefficients**: The coefficients associated with the continuous basis functions (size: 63)
  * **coefficientErrors**: Basis function coefficient errors (size: 63)
  * **coefficientCorrelationMatrix**: The correlation matrix on the coefficients (size: 63 x 63)
  * **transitIds**: The transit identifiers of the epoch spectra contributing to this spectrum (size: nEpoch)
  * **L**: The decomposed covariance matrix on the coefficients, $\mathrm{cov}(\text{coefficients}) = \boldsymbol{\mathsf{L}} \boldsymbol{\mathsf{L}}^T$
  * **flux**: The integrated flux of the spectrum computed in pseudo-wavelength space in unit of e-/s
  * **fluxError**: The uncertainty on integrated flux in unit of e-/s
  
  As an illustration, the reduced chi-square from all the BP spectra contained in the list `specs` can be printed through
```python
for spec in specs:
  print("{} {}".format(spec.sourceId, spec.bpSpec.chi2r if spec.bpSpec is not None else ""))
```

#### Sampling of the GravLens BP/RP mean spectra

The `coefficients` vectors from the GravLens BP and RP mean spectra are the linear coefficients associated to a set of basis functions that allows a continuous representation of the spectra. Two sampling schemes are provided by the GaiaGravLensXPy software:

  * **Pseudo-wavelength sampling** \[e-/s/pixel\]: pseudo-wavelength is an arbitrary coordinate system used for the *internal calibration* of the BP/RP spectra. This coordinate system corresponds to the CCD coordinate associated to a specific observing condition of the satellite (the so-called *calibration units*, composed of the field of view; the on-board mission time; the CCD row; the across-scan coordinate; the gates activation; the windows class; the across-scan rate and the on along-scan and across-scan centering errors). The GravLens BP/RP spectra cover the pseudo-wavelength range from -3 to 63 pixel. Pseudo-wavelength sampling is achieve by calling the `f = spec.xpSpec.sample_pseudo_wavelength(x)` method where `xpSpec` stands for `bpSpec`or `rpSpec` and `x` is an array of pseudo-wavelengths.
  
  * **Wavelength sampling** \[e-/s/nm\]: BP spectra approximately cover the  wavelength range from 300 nm to 700 nm whereas RP spectra cover the wavelength range from 600 nm to 1100 nm. Wavelength sampling is achieve by calling the `f = spec.xpSpec.sample_wavelength(l)` method where `xpSpec` stands for `bpSpec`or `rpSpec` and `l` is an array of wavelengths expressed in nm.

Both methods take an additional `error` parameter that specify the kind of the uncertainty that are returned by the `sample_pseudo_wavelength(x, error)` and `sample_wavelength(l, error)` methods:

  * If `error == None`, then no estimation of the uncertainty is computed and the returned value only consist of the sampled flux.
  * If `error == 'err'`, then the sampled flux and the uncertainty on the sampled flux are returned in a tuple as `f,ferr = spec.xpSpec.sample_pseudo_wavelength(x, error='err')` and `f, ferr = spec.xpSpec.sample_wavelength(l, error='err')`
  * If `error == 'cov'`, then the sampled flux and the full covariance matrix on the sampled flux are returned in a tuple as `f,C = spec.xpSpec.sample_pseudo_wavelength(x, error='cov')` and `f, C = spec.xpSpec.sample_wavelength(l, error='cov')`
  * If `error == 'L'`, then the sampled flux and the decomposed covariance matrix on the sampled flux are returned in a tuple as `f,L = spec.xpSpec.sample_pseudo_wavelength(x, error='L')` and `f, L = spec.xpSpec.sample_wavelength(l, error='L')`
  
The relations between the uncertainty on the sampled flux, `ferr`, the covariance matrix, `C`, and the decomposed covariance matrix are $\boldsymbol{\mathsf{C}} = \boldsymbol{\mathsf{L}} \boldsymbol{\mathsf{L}}^T$ and $\mathrm{ferr} = \sqrt{\mathrm{diag}(\boldsymbol{\mathsf{C}})}$. As an illustrative example, we sample here the BP spectrum of the `XpMeanSpectrum` object `spec` over 1000 points uniformly distributed in wavelength and pseudo-wavelength space and compute their uncertainties as
```python
import numpy as np

# Pseudo-wavelength sampling
x = np.linspace(0, 60, 1000) # Unit of pixel
fpseudo, fpseudo_err = spec.bpSpec.sample_pseudo_wavelength(x, error='err') # fpseudo and fpseudo_err in [e-/s/pixel]

# Wavelength sampling
l = np.linspace(300, 1100, 1000) # Unit of nm
fwave, fwave_err = spec.bpSpec.sample_wavelength(l, error='err') # fwave and fwave_err in [e-/s/nm]
```

#### Export to astropy table

Sampled spectra can easily be exported to an astropy table using the `to_table(wavelengtSpace=False,x=None)` method from the `MeanSpectrum` class. The `to_table` method has two optional parameters `wavelengtSpace` , that is set to `True` if the export should be done in wavelength space or in pseudo-wavelength space otherwise; and `x` that is the wavelength (if `wavelengtSpace==True`) or pseudo-wavelength (if `wavelengtSpace==False`) points where the spectra should be sampeld. If `x==None`, then `x = [300, 301, ..., 1100]` nm if `wavelengtSpace==True` or `x = [0, 0.1, ..., 60]` if `wavelengtSpace==False`.

Astropy tables of the sampled spectra can, for example, be created using the code snippet
```python
import numpy as np

# Export the BP spectrum sampled in pseudo-wavelength to an astropy table
x = np.linspace(0, 60, 1000) # Unit of pixel
tx = spec.bpSpec.to_table(False,x)

# Export the BP spectrum sampled in wavelengths to an astropy table
l = np.linspace(300, 1100, 1000) # Unit of nm
tl = spec.bpSpec.to_table(True,l)
```

where `tx` is then composed of three columns

 * `tx['pseudowavelength']` in unit of pixel
 * `tx['flux']` and `tx['flux_error']` in unit of electron/second/pixel
 
 and `tl` is composed of

 * `tl['wavelength']` in unit of nm
 * `tl['flux']` and `tl['flux_error']` in unit of electron/second/nm.

#### BP/RP dispersion functions

The correspondences between pseudo-wavelength (expressed in pixel) and wavelength (expressed in nm) are given by the *dispersion function* associated to the *Gaia* BP and RP spectro-photometers. These can be accessed through 
```python
from gaiagravlensxpy import get_dispersion_function

# Get the BP dispersion function
bpdisp = get_dispersion_function('bp')

# Get the RP dispersion function
rpdisp = get_dispersion_function('rp')
```
Wavelengths can then be retrieved from pseudo-wavelengths as
```python
x = np.linspace(0, 60, 1000)
lbp = bpdisp.get_wavelength(x)
lrp = rpdisp.get_wavelength(x)
```
and conversely, pseudo-wavelengths can be retrieved from wavelengths as
```python
l = np.linspace(300, 1100, 1000)
xbp = bpdisp.get_pseudo_wavelength(l)
xrp = rpdisp.get_pseudo_wavelength(l)
```

The $k$-th order derivatives of the dispersions functions can be computed from the `get_pseudo_wavelength(l, diff=k)` and `get_wavelength(l, diff=k)` methods.

#### GravLens binary flags

The `spec.bpSpec.flags` and `spec.rpSpec.flags` fields consists of binary OR combinations of 13 binary flag values that are

| Bit | Name                   | Value | Description                                                            |
|-----|------------------------|-------|------------------------------------------------------------------------|
|  0  | EPOCH\_ALL\_MASKED     |    1  | Some epoch spectra have all samples masked.                            | 
|  1  | EPOCH\_NEGATIVE\_FLUX  |    2  | Some epoch spectra  have negative integrated flux.                     | 
|  2  | EPOCH\_MANY\_OUTLIERS  |    4  | Some epoch spectra have more than 10% of rejected samples.             | 
|  3  | EPOCH\_LARGE\_NOISE    |    8  | Some epoch spectra have mean value of the noise that is larger than 2. | 
|  4  | EPOCH\_NEGATIVE\_NOISE |   16  | Some epoch spectra have negative noise estimation.                     | 
|  5  | EPOCH\_LARGE\_MSE      |   32  | Some epoch spectra have mean square error that is larger than 2.       | 
|  6  | LARGE\_SCORE           |   64  | Reduced chi-squared is larger than 2.                                  | 
|  7  | UNDERCONSTRAINED       |  128  | Degree of freedom &lt; 0.                                              | 
|  8  | MANY\_OUTLIERS         |  256  | More than 10% of the samples were rejected during the fit.             | 
|  9  | LOW\_NEPOCH            |  512  | This spectrum is based on less than 5 epoch transits.                  | 
| 10  | LOW\_SNR               | 1024  | This spectrum has a S/N less than 2.                                   | 
| 11  | NEGATIVE\_TOTAL\_FLUX  | 2048  | This spectrum has a negative total flux.                               | 
| 12  | NOT\_CONVERGED         | 4096  | The internal calibration procedure did not converged.                  |

In order to facilitate the interpretation of these binary flags, conveniency methods are provided by the GaiaGravLensXPy software. First, the `Flag.get_flags(flags)` method allows to extract the flags information (bit, name, value and description) from a given integer value. To print the information contained in the BP flags, for example, one must do
```python
from gaiagravlensxpy import Flag
for flag in Flag.get_flags(spec.bpSpec.flags):
        print(f"{flag.bit:}, {flag.value:}, {flag.name:}, {flag.description:}")
```

A shorter output can be obtained by concatenating the names of the flags through the `Flag.flags_to_str(flags)` method, as for example,
```python
from gaiagravlensxpy import Flag
print(Flag.flags_to_str(1234))
```
outputs `EPOCH_NEGATIVE_FLUX | EPOCH_NEGATIVE_NOISE | LARGE_SCORE | UNDERCONSTRAINED | LOW_SNR`.

A dictionary containing mapping the bit index and flags can be obtained from the `Flag.get_all_flags()` method
```python
from gaiagravlensxpy import Flag
for bit,flag in Flag.get_all_flags().items():
  print(f"| {bit:2d} | {flag.name:20s} | {flag.value:4d} | {flag.description:70s} | ")
```

#### Plotting  the GravLens BP/RP mean spectra

Finally, to plot the GravLens BP/RP mean spectra, one should use the `plot(wavelengtSpace=False,x=None)` method from the `XpMeanSpectrum` class. The arguments of the `plot` method are the same as those of the `to_table` method from the `MeanSpectrum`, which are previously described.

The code below shows a full running example of the plot of a set of spectra
```python
from gaiagravlensxpy import XpMeanSpectrumReader
import matplotlib.pyplot as plt

source_ids = [3361094861571960769, 3361094861571960771]
for spec in XpMeanSpectrumReader.from_source_ids(source_ids, login=True):
        fig = spec.plot(wavelengtSpace=False)
        fig.savefig(str(spec.sourceId) + '.png', format='png', bbox_inches='tight')
        plt.close(fig)
```
The resulting plots are shown below

![3361094861571960769](docs/figures/3361094861571960769.png  "3361094861571960769.png")
![3361094861571960771](docs/figures/3361094861571960771.png  "3361094861571960771.png")

## License
This project is licensed under the terms included in the [LICENSE.txt](LICENSE.txt) file.
