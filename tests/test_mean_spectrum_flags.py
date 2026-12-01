# (C) Copyright Ludovic Delchambre, STAR institute, University of Liège, Belgium, 2026
#
# This file is subject to the terms and conditions defined in LICENSE.txt,
# which is a part of this source code package. No part of the package,
# including this file, may be copied, modified, propagated or distributed except
# according to the terms contained in the file LICENSE.txt

"""
Test of the GravLens flags.

Owing to thi simplicity, no unit test is provided for the gaiagravlensxpy.Flag
class but a simple example code is provided.

@author: Ludovic Delchambre <ldelchambre@uliege.be>
"""
from gaiagravlensxpy import Flag
    
# Test of the Flag
if __name__ == '__main__':
    import numpy as np
    
    # Get a random flag in [0, 8192[
    flags = np.random.randint(0,2**13)
    
    # Print the flag value
    print("  Flag value: {} (hexadecimal value: {})".format(flags, hex(flags)))
    
    # Print the string representation of the flag value
    print("String value: {}".format(Flag.flags_to_str(flags)))
    
    # Print a detailed representation of the binary flags composing the flag value
    print("              {:3s} {:5s} {:20s} {}".format("Bit", "Value", "Name", "Description"))
    print("              {:3s} {:5s} {:20s} {}".format("---", "-----", "----", "-----------"))
    for f in Flag.get_flags(flags):
        print("              "
              "{:3d} {:5d} {:20s} {}".format(f.bit, f.value, f.name, f.description))
