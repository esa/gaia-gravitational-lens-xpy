# (C) Copyright Ludovic Delchambre, STAR institute, University of Liège, Belgium, 2026
#
# This file is subject to the terms and conditions defined in LICENSE.txt,
# which is a part of this source code package. No part of the package,
# including this file, may be copied, modified, propagated or distributed except
# according to the terms contained in the file LICENSE.txt

"""
Define the resource path.

Variable:
    - resources_path: Path to the resource directory.

@author: Ludovic Delchambre <ldelchambre@uliege.be>
"""
from os.path import abspath, dirname

# Path to the resource files
resources_path = abspath(dirname(__file__)) + '/'
