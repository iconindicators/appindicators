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
Prerequisites:
    Create
        122848-filtered.tar.xz
    by running
        filter_ticon4.py

    Download
        GESLA4_ALL.csv
    from the link
        GESLA-3 CSV META-DATA FILE
    at
        https://gesla787883612.wordpress.com/downloads


This script creates Python3 data structures which map:

    Country code (ISO 3166-1 alpha-3) to country name
    Country code (ISO 3166-1 alpha-3) to tide gauge names
    Tide gauge name to country code
    Tide gauge name to human readable tide gauge name
    Tide gauge name to latitude & longitude

and prints all the data structures to the console.

Copy the console content and paste into
    countries_gauges.py
'''


import csv
import io
import tarfile

from pathlib import Path


# Country codes and corresponding names.
#
# Obtained from "Officially assigned code elements":
#     https://en.wikipedia.org/wiki/ISO_3166-1_alpha-3
# (click 'edit' to view raw text)
_COUNTRY_CODES_AND_NAMES = {
    "ABW" : "Aruba",
    "AFG" : "Afghanistan",
    "AGO" : "Angola",
    "AIA" : "Anguilla",
    "ALA" : "Åland Islands",
    "ALB" : "Albania",
    "AND" : "Andorra",
    "ARE" : "United Arab Emirates",
    "ARG" : "Argentina",
    "ARM" : "Armenia",
    "ASM" : "American Samoa",
    "ATA" : "Antarctica",
    "ATF" : "French Southern and Antarctic Lands",
    "ATG" : "Antigua and Barbuda",
    "AUS" : "Australia",
    "AUT" : "Austria",
    "AZE" : "Azerbaijan",
    "BDI" : "Burundi",
    "BEL" : "Belgium",
    "BEN" : "Benin",
    "BES" : "Caribbean Netherlands",
    "BFA" : "Burkina Faso",
    "BGD" : "Bangladesh",
    "BGR" : "Bulgaria",
    "BHR" : "Bahrain",
    "BHS" : "The Bahamas",
    "BIH" : "Bosnia and Herzegovina",
    "BLM" : "Saint Barthélemy",
    "BLR" : "Belarus",
    "BLZ" : "Belize",
    "BMU" : "Bermuda",
    "BOL" : "Bolivia",
    "BRA" : "Brazil",
    "BRB" : "Barbados",
    "BRN" : "Brunei Darussalam",
    "BTN" : "Bhutan",
    "BVT" : "Bouvet Island",
    "BWA" : "Botswana",
    "CAF" : "Central African Republic",
    "CAN" : "Canada",
    "CCK" : "Cocos (Keeling) Islands",
    "CHE" : "Switzerland",
    "CHL" : "Chile",
    "CHN" : "China",
    "CIV" : "Ivory Coast",
    "CMR" : "Cameroon",
    "COD" : "Democratic Republic of the Congo",
    "COG" : "Republic of the Congo",
    "COK" : "Cook Islands",
    "COL" : "Colombia",
    "COM" : "Comoros",
    "CPV" : "Cabo Verde",
    "CRI" : "Costa Rica",
    "CUB" : "Cuba",
    "CUW" : "Curaçao",
    "CXR" : "Christmas Island",
    "CYM" : "Cayman Islands",
    "CYP" : "Cyprus",
    "CZE" : "Czechia",
    "DEU" : "Germany",
    "DJI" : "Djibouti",
    "DMA" : "Dominica",
    "DNK" : "Denmark",
    "DOM" : "Dominican Republic",
    "DZA" : "Algeria",
    "ECU" : "Ecuador",
    "EGY" : "Egypt",
    "ERI" : "Eritrea",
    "ESH" : "Western Sahara",
    "ESP" : "Spain",
    "EST" : "Estonia",
    "ETH" : "Ethiopia",
    "FIN" : "Finland",
    "FJI" : "Fiji",
    "FLK" : "Falkland Islands (Malvinas)",
    "FRA" : "France",
    "FRO" : "Faroe Islands",
    "FSM" : "Federated States of Micronesia",
    "GAB" : "Gabon",
    "GBR" : "United Kingdom",
    "GEO" : "Georgia",
    "GGY" : "Bailiwick of Guernsey",
    "GHA" : "Ghana",
    "GIB" : "Gibraltar",
    "GIN" : "Guinea",
    "GLP" : "Guadeloupe",
    "GMB" : "The Gambia",
    "GNB" : "Guinea-Bissau",
    "GNQ" : "Equatorial Guinea",
    "GRC" : "Greece",
    "GRD" : "Grenada",
    "GRL" : "Greenland",
    "GTM" : "Guatemala",
    "GUF" : "French Guiana",
    "GUM" : "Guam",
    "GUY" : "Guyana",
    "HKG" : "Hong Kong",
    "HMD" : "Heard Island and McDonald Islands",
    "HND" : "Honduras",
    "HRV" : "Croatia",
    "HTI" : "Haiti",
    "HUN" : "Hungary",
    "IDN" : "Indonesia",
    "IMN" : "Isle of Man",
    "IND" : "India",
    "IOT" : "British Indian Ocean Territory",
    "IRL" : "Republic of Ireland",
    "IRN" : "Iran, Islamic Republic of",
    "IRQ" : "Iraq",
    "ISL" : "Iceland",
    "ISR" : "Israel",
    "ITA" : "Italy",
    "JAM" : "Jamaica",
    "JEY" : "Jersey",
    "JOR" : "Jordan",
    "JPN" : "Japan",
    "KAZ" : "Kazakhstan",
    "KEN" : "Kenya",
    "KGZ" : "Kyrgyzstan",
    "KHM" : "Cambodia",
    "KIR" : "Kiribati",
    "KNA" : "Saint Kitts and Nevis",
    "KOR" : "South Korea",
    "KWT" : "Kuwait",
    "LAO" : "Laos",
    "LBN" : "Lebanon",
    "LBR" : "Liberia",
    "LBY" : "Libya",
    "LCA" : "Saint Lucia",
    "LIE" : "Liechtenstein",
    "LKA" : "Sri Lanka",
    "LSO" : "Lesotho",
    "LTU" : "Lithuania",
    "LUX" : "Luxembourg",
    "LVA" : "Latvia",
    "MAC" : "Macau",
    "MAF" : "Collectivity of Saint Martin",
    "MAR" : "Morocco",
    "MCO" : "Monaco",
    "MDA" : "Moldova",
    "MDG" : "Madagascar",
    "MDV" : "Maldives",
    "MEX" : "Mexico",
    "MHL" : "Marshall Islands",
    "MKD" : "North Macedonia",
    "MLI" : "Mali",
    "MLT" : "Malta",
    "MMR" : "Myanmar",
    "MNE" : "Montenegro",
    "MNG" : "Mongolia",
    "MNP" : "Northern Mariana Islands",
    "MOZ" : "Mozambique",
    "MRT" : "Mauritania",
    "MSR" : "Montserrat",
    "MTQ" : "Martinique",
    "MUS" : "Mauritius",
    "MWI" : "Malawi",
    "MYS" : "Malaysia",
    "MYT" : "Mayotte",
    "NAM" : "Namibia",
    "NCL" : "New Caledonia",
    "NER" : "Niger",
    "NFK" : "Norfolk Island",
    "NGA" : "Nigeria",
    "NIC" : "Nicaragua",
    "NIU" : "Niue",
    "NLD" : "Kingdom of the Netherlands",
    "NOR" : "Norway",
    "NPL" : "Nepal",
    "NRU" : "Nauru",
    "NZL" : "New Zealand",
    "OMN" : "Oman",
    "PAK" : "Pakistan",
    "PAN" : "Panama",
    "PCN" : "Pitcairn Islands",
    "PER" : "Peru",
    "PHL" : "Philippines",
    "PLW" : "Palau",
    "PNG" : "Papua New Guinea",
    "POL" : "Poland",
    "PRI" : "Puerto Rico",
    "PRK" : "North Korea",
    "PRT" : "Portugal",
    "PRY" : "Paraguay",
    "PSE" : "State of Palestine",
    "PYF" : "French Polynesia",
    "QAT" : "Qatar",
    "REU" : "Réunion",
    "ROU" : "Romania",
    "RUS" : "Russia",
    "RWA" : "Rwanda",
    "SAU" : "Saudi Arabia",
    "SDN" : "Sudan",
    "SEN" : "Senegal",
    "SGP" : "Singapore",
    "SGS" : "South Georgia and the South Sandwich Islands",
    "SHN" : "Saint Helena, Ascension and Tristan da Cunha",
    "SJM" : "Svalbard and Jan Mayen",
    "SLB" : "Solomon Islands",
    "SLE" : "Sierra Leone",
    "SLV" : "El Salvador",
    "SMR" : "San Marino",
    "SOM" : "Somalia",
    "SPM" : "Saint Pierre and Miquelon",
    "SRB" : "Serbia",
    "SSD" : "South Sudan",
    "STP" : "São Tomé and Príncipe",
    "SUR" : "Suriname",
    "SVK" : "Slovakia",
    "SVN" : "Slovenia",
    "SWE" : "Sweden",
    "SWZ" : "Eswatini",
    "SXM" : "Sint Maarten",
    "SYC" : "Seychelles",
    "SYR" : "Syria",
    "TCA" : "Turks and Caicos Islands",
    "TCD" : "Chad",
    "TGO" : "Togo",
    "THA" : "Thailand",
    "TJK" : "Tajikistan",
    "TKL" : "Tokelau",
    "TKM" : "Turkmenistan",
    "TLS" : "East Timor",
    "TON" : "Tonga",
    "TTO" : "Trinidad and Tobago",
    "TUN" : "Tunisia",
    "TUR" : "Turkey",
    "TUV" : "Tuvalu",
    "TWN" : "Taiwan",
    "TZA" : "Tanzania",
    "UGA" : "Uganda",
    "UKR" : "Ukraine",
    "UMI" : "United States Minor Outlying Islands",
    "URY" : "Uruguay",
    "USA" : "United States",
    "UZB" : "Uzbekistan",
    "VAT" : "Vatican City",
    "VCT" : "Saint Vincent and the Grenadines",
    "VEN" : "Venezuela",
    "VGB" : "British Virgin Islands",
    "VIR" : "United States Virgin Islands",
    "VNM" : "Vietnam",
    "VUT" : "Vanuatu",
    "WLF" : "Wallis and Futuna",
    "WSM" : "Samoa",
    "YEM" : "Yemen",
    "ZAF" : "South Africa",
    "ZMB" : "Zambia",
    "ZWE" : "Zimbabwe" }


def run():
    '''
    Program proper...
    '''
    directory = Path( __file__ ).parent
    input_file_122848 = directory / "122848-filtered.tar.xz"
    input_file_gesla4 = directory / "GESLA4_ALL.csv"
    output_file = directory / "countries_gauges.py"

    output_file.unlink( missing_ok = True )

    # Extract a list of tide gauge names from the filtered 122848.
    #
    # Column format:
    #     tide_gauge_name,
    #     constituent,
    #     amplitude,
    #     phase,
    #     constituent,
    #     amplitude,
    #     phase,
    #     ...
    print( "Extracting tide gauge names from filtered 122848..." )
    tide_gauges_in_122848_filtered = [ ]
    with tarfile.open( input_file_122848, "r:xz" ) as tar:
        for member in tar.getmembers():
            file_ = tar.extractfile( member )
            content = io.TextIOWrapper( file_, encoding = "utf-8" )
            csv_reader = csv.reader( content )
            for row in csv_reader:
                tide_gauge_name = row[ 0 ]
                if not tide_gauge_name.startswith( '#' ):
                    if tide_gauge_name not in tide_gauges_in_122848_filtered:
                        tide_gauges_in_122848_filtered.append( tide_gauge_name )


    # For each tide gauge name in the filtered 122848, extract the corresponding
    # human readable tide gauge name from GESLA4_ALL.
    #
    # Column format for GESLA4_ALL.csv
    #     FILE NAME,
    #     SITE NAME,
    #     SITE CODE,
    #     COUNTRY,
    #     CONTRIBUTOR (ABBREVIATED),
    #     CONTRIBUTOR (FULL),
    #     CONTRIBUTOR WEBSITE,
    #     CONTRIBUTOR CONTACT,
    #     ORGINATOR,
    #     ORIGINATOR WEBSITE,
    #     ORIGINATOR CONTACT,
    #     LATITUDE,
    #     LONGITUDE,
    #     ...
    print( "Extracting human-readable tide gauge names, latitude and longitude from GESLA4_ALL..." )
    tide_gauge_name_to_country_code = { }
    tide_gauge_name_to_human_readable = { }
    tide_gauge_name_to_latitude_longitude = { }
    with open( input_file_gesla4, mode = 'r', encoding = "utf-8" ) as file:
        csv_reader = csv.reader( file )
        next( csv_reader )
        for row in csv_reader:
            tide_gauge_name = row[ 0 ]
            if tide_gauge_name in tide_gauges_in_122848_filtered:
                country_code = row[ 3 ]

                tide_gauge_name_to_country_code[ tide_gauge_name ] = (
                    country_code )

                tide_gauge_name_to_human_readable[ tide_gauge_name ] = (
                    row[ 1 ].replace( '_', ' ' ) )

                latitude = row[ 11 ].strip().rstrip( '0' )
                longitude = row[ 12 ].strip().rstrip( '0' )
                tide_gauge_name_to_latitude_longitude[ tide_gauge_name ] = (
                    ( latitude, longitude ) )


    # Map country code to country name.
    print( "Map country codes to country names..." )
    country_code_to_country_name = { }
    for country_code in tide_gauge_name_to_country_code.values():
        if country_code not in country_code_to_country_name:
            country_code_to_country_name[ country_code ] = (
                _COUNTRY_CODES_AND_NAMES[ country_code ] )


    # Write output file.
    print( f"Creating { output_file }..." )
    with open( output_file, mode = 'w', encoding = "utf-8" ) as outfile:
        outfile.write( '''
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

'''[ 1 : ] ) # Remove leading carriage return.


        outfile.write( '''
\'\'\'
DO NOT EDIT!
The contents of this file must be created by the script:
\tcreate_gauge_country_metadata.py
\'\'\'

''' )

        string = "COUNTRY_CODE_TO_COUNTRY_NAME = {\n"
        for country_code in sorted( country_code_to_country_name.keys() ):
            string += f"    \"{ country_code }\" : "
            string += f"_( \"{ country_code_to_country_name[ country_code ] }\" ),\n"

        outfile.write( string[ 0 : -2 ] + ' }\n\n\n' )


        string = "COUNTRY_CODE_TO_TIDE_GAUGE_NAMES = {\n"
        indent = "        "
        newline = '\n'
        header = "\"," + newline + indent + '\"'
        for country_code in sorted( set( tide_gauge_name_to_country_code.values() ) ):
            tide_gauge_names = [
                tide_gauge_name
                for tide_gauge_name, country_code_ in tide_gauge_name_to_country_code.items()
                if country_code == country_code_ ]

            string += f"    \"{ country_code }\" : [{ newline }{ indent }\""

            string_ = f"{ header.join( sorted( tide_gauge_names ) ) },\n"
            string += string_[ 0 : -2 ] + "\" ],\n\n"

        outfile.write( string[ 0 : -3 ] + ' }\n\n\n' )


        string = "TIDE_GAUGE_NAME_TO_COUNTRY_CODE = {\n"
        for tide_gauge_name in sorted( tide_gauge_name_to_country_code.keys() ):
            country_code = tide_gauge_name_to_country_code[ tide_gauge_name ]
            string += f"    \"{ tide_gauge_name }\" : \"{ country_code }\",\n"

        outfile.write( string[ 0 : -2 ] + ' }\n\n\n' )


        string = "TIDE_GAUGE_NAME_TO_HUMAM_READABLE = {\n"
        for tide_gauge_name in sorted( tide_gauge_name_to_human_readable.keys() ):
            tide_gauge_name_human_readable = (
                tide_gauge_name_to_human_readable[ tide_gauge_name ].title() ) # Some countries are all capitals.

            string += f"    \"{ tide_gauge_name }\" : \n"
            string += f"{ indent }_( \"{ tide_gauge_name_human_readable }\" ),\n\n"

        outfile.write( string[ 0 : -3 ] + ' }\n\n\n' )


        string = "TIDE_GAUGE_NAME_TO_LATITUDE_LONGITUDE = {\n"
        for tide_gauge_name in sorted( tide_gauge_name_to_latitude_longitude.keys() ):
            latitude_longitude = tide_gauge_name_to_latitude_longitude[ tide_gauge_name ]
            string += f"    \"{ tide_gauge_name }\" : \n"
            string += f"{ indent } { latitude_longitude },\n\n"

        outfile.write( string[ 0 : -3 ] + ' }\n' )

    print( "Done!" )
    return str( output_file )


if __name__ == "__main__":
    run()
