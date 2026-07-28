#!/usr/bin/env python3
# -*- coding: utf-8 -*-


# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.



'''
Create a filtered version of the TICON-4 tidal constants/constituents data.

Requires
    122848.csv
from    
    https://www.seanoe.org/data/00980/109129

Iterate 122848.csv and
    Drop lines which do not contain "No obvious issues".

    Drop lines with a spurious tide gauge name (contains "crms" or "ioc_").

    Group observations and constituents by tide gauge name and country.

    Treat tide gauges with the same name and country as identical.  For such
    tide gauges, keep the tide gauge with the most observations and discard the
    rest.

The output file
    122848-filtered.tar.xv
comprises a single csv file which contains a header followed by rows of data,
each of which pertains to a tide gauge:

    tide_gauge_name,constituent,amplitude,phase,constituent,amplitude,phase,...
'''


import csv
import tarfile

from pathlib import Path


def run():
    '''
    Program proper...
    '''
    directory = Path( __file__ ).parent
    input_file = directory / "122848.csv"
    base_name = str( input_file ).split( '.csv', maxsplit = 1 )[ 0 ]
    output_file = directory / f"{ base_name }-filtered.csv"
    output_file_tar = directory / f"{ base_name }-filtered.tar.xz"

    output_file.unlink( missing_ok = True )
    output_file_tar.unlink( missing_ok = True )


    # Group constituent data by tide gauge name.
    #
    # Column format for 122848.csv
    #     lat
    #     lon
    #     con
    #     amp
    #     pha
    #     amp_std,
    #     pha_std
    #     missing_obs
    #     no_of_obs
    #     years_of_obs
    #     start_date
    #     end_date
    #     gesla_source
    #     tide_gauge_name
    #     type
    #     country
    #     record_quality
    #     datum_information
    print( f"Filtering { input_file }" )
    tide_gauge_name_country_to_obs_constituents = { }
    with open( input_file, mode = 'r', encoding = "utf-8" ) as file:
        csv_reader = csv.reader( file )
        next( csv_reader )
        for row in csv_reader:
            if "No obvious issues" not in row:
                continue

            constituent = row[ 2 ]
            amplitude = row[ 3 ]
            phase = row[ 4 ]
            no_of_obs = row[ 8 ]
            tide_gauge_name = row[ 13 ]
            country = row[ 15 ]

            # Drop spurious tide gauge names.
            if "crms" in tide_gauge_name or "ioc_" in tide_gauge_name:
                continue

            key = ( tide_gauge_name, country )

            if key not in tide_gauge_name_country_to_obs_constituents:
                tide_gauge_name_country_to_obs_constituents[ key ] = [ no_of_obs ]

            tide_gauge_name_country_to_obs_constituents[ key ] = (
                tide_gauge_name_country_to_obs_constituents[ key ] +
                [ constituent, amplitude, phase ] )


    # Some tide gauges represent essentially the same geographic location.
    #
    # The companion document
    #     GESLA4_ALL.csv
    # from
    #     https://gesla787883612.wordpress.com/downloads
    #
    # lists each tide gauge name (identical to that in 122848.csv) and the
    # corresponding human-readable name.
    #
    # In 122848.csv, the equivalent human-readable name may be obtained from the
    # tide gauge name by dropping everything after the first '-'.
    #
    # A tide gauge is deemed the same as another if the equivalent human-readable
    # tide gauge name and country are the same.
    #
    # In this event, keep only the tide gauge with the most observations.
    #
    # NOTE: Although the following tide gauges appear to be identical (the same
    # human-readable name and matching latitude and longitude), the country is
    # different and so have been retained:
    #
    #     Bermuda
    #         bermuda-259-gbr-uhslc_fd : GBR
    #         bermuda-2695540-usa-noaa : USA
    #
    #     Chuuk
    #         chuuk-054a-fsm-uhslc_rq : FSM
    #         chuuk-1840000-usa-noaa : USA
    #
    #     Cochino Pequeno
    #         cochino_pequeno-269a-hnd-uhslc_rq : HND
    #         cochino_pequeno-9653601-usa-noaa : USA
    #
    #     Dakar
    #         dakar-223-sen-uhslc_fd : SEN
    #         dakar-7691360-usa-noaa : USA
    #
    #     Diego Garcia
    #         diego_garcia-104-gbr-uhslc_fd : GBR
    #         diego_garcia-2431000-usa-noaa : USA
    #
    #     Guantanamo Bay
    #         guantanamo_bay-251a-cub-uhslc_rq : CUB
    #         guantanamo_bay-9731158-usa-noaa : USA
    #
    #     Kaohsiung
    #         kaohsiung-340-twn-uhslc_fd : TWN
    #         kaohsiung-340a-chn-uhslc_rq : CHN
    #
    #     Keelung
    #         keelung-341-twn-uhslc_fd : TWN
    #         keelung-341a-chn-uhslc_rq : CHN
    #
    #     Kwajalein
    #         kwajalein-055-mhl-uhslc_fd : MHL
    #         kwajalein-1820000-usa-noaa : USA
    #
    #     Lagos
    #         lagos-233a-nga-uhslc_rq : NGA
    #         lagos-7641400-usa-noaa : USA
    #
    #     Pago Pago
    #         pago_pago-056-asm-uhslc_fd : ASM
    #         pago_pago-1770000-usa-noaa : USA
    #
    #     Roseau
    #         roseau-786-dom-uhslc_fd : DOM
    #         roseau-786a-dma-uhslc_rq : DMA
    #
    #     Settlement Point
    #         settlement_point-257-bhs-uhslc_fd : BHS
    #         settlement_point-9710441-usa-noaa : USA
    #
    #     St Helena
    #         st_helena-292a-shn-uhslc_rq : SHN
    #         st_helena-sth-gbr-noc : GBR
    #
    #     Suva
    #         suva-018-fji-uhslc_fd : FJI
    #         suva-1910000-usa-noaa : USA
    #
    #     Valparaiso
    #         valparaiso-081-chl-uhslc_fd : CHL
    #         valparaiso-9963950-usa-noaa : USA
    tide_gauge_name_base_country_to_tide_gauge_name_obs_constituents = { }
    for tide_gauge_name_country, obs_constituents in (
        tide_gauge_name_country_to_obs_constituents.items() ):

        tide_gauge_name = tide_gauge_name_country[ 0 ]
        tide_gauge_name_base = tide_gauge_name.split( '-' )[ 0 ]
        country = tide_gauge_name_country[ 1 ]

        key = ( tide_gauge_name_base, country )

        if key not in tide_gauge_name_base_country_to_tide_gauge_name_obs_constituents:
            tide_gauge_name_base_country_to_tide_gauge_name_obs_constituents[ key ] = (
                [ tide_gauge_name ] + obs_constituents )

        else:
            no_of_obs = obs_constituents[ 0 ]
            constituents = obs_constituents[ 1 : ]

            no_of_obs_existing = (
                tide_gauge_name_base_country_to_tide_gauge_name_obs_constituents[ key ][ 1 ] )

            if float( no_of_obs ) > float( no_of_obs_existing ):
                tide_gauge_name_base_country_to_tide_gauge_name_obs_constituents[ key ] = (
                    [ tide_gauge_name ] + [ no_of_obs ] + constituents )


    # Write to file.
    with open( output_file, mode = 'w', encoding = "utf-8" ) as outfile:
        acknowledgement ='''
            This file has been created from 122848.csv obtained via:
                https://www.seanoe.org/data/00980/109129

            Acknowledgements:

            Hart-Davis Michael, Dettmering Denise, Seitz Florian (2025).
            TICON-4: TIdal CONstants based on GESLA-4 sea-level records.
            SEANOE.
            https://doi.org/10.17882/109129

            Piccioni Gaia, Dettmering Denise, Bosch Wolfgang, Seitz Florian (2019).
            TICON: TIdal CONstants based on GESLA sea-level records from globally located tide gauges.
            Geoscience Data Journal. 6 (2). 97-104.
            https://doi.org/10.1002/gdj3.72
            https://archimer.ifremer.fr/doc/00838/94993/
            '''

        for line in acknowledgement.splitlines():
            outfile.write( f"# { line }\n" )

        outfile.write( "# tide_gauge_name,constituent,amplitude,phase,constituent,amplitude,phase,...\n" )

        for (
            tide_gauge_name_obs_constituents ) in (
            tide_gauge_name_base_country_to_tide_gauge_name_obs_constituents.values() ):

            tide_gauge_name_constituents = (
                [ tide_gauge_name_obs_constituents[ 0 ] ]
                +
                tide_gauge_name_obs_constituents[ 2 : ] )

            outfile.write( ','.join( tide_gauge_name_constituents ) + '\n' )

    print( f"Created { output_file }" )

    print( f"Compressing to tar.xz { output_file }" )
    with tarfile.open( output_file_tar, "w:xz" ) as tar:
        tar.add( output_file, arcname = output_file.name )

    output_file.unlink( missing_ok = True )

    print( f"Created { output_file_tar }" )

    return str( output_file_tar )


if __name__ == "__main__":
    run()
