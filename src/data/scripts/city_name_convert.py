## converting the csv to a parquet 


import pandas as pd
import json 

from pathlib import Path
from pyarrow import csv, parquet
import pyarrow as pa
import pyarrow.compute as pc

# source: https://www.kaggle.com/datasets/crawford/us-census-city-and-place-names?resource=download

fips_to_abbr = {
    '01': 'AL', '02': 'AK', '04': 'AZ', '05': 'AR', '06': 'CA',
    '08': 'CO', '09': 'CT', '10': 'DE', '11': 'DC', '12': 'FL',
    '13': 'GA', '15': 'HI', '16': 'ID', '17': 'IL', '18': 'IN',
    '19': 'IA', '20': 'KS', '21': 'KY', '22': 'LA', '23': 'ME',
    '24': 'MD', '25': 'MA', '26': 'MI', '27': 'MN', '28': 'MS',
    '29': 'MO', '30': 'MT', '31': 'NE', '32': 'NV', '33': 'NH',
    '34': 'NJ', '35': 'NM', '36': 'NY', '37': 'NC', '38': 'ND',
    '39': 'OH', '40': 'OK', '41': 'OR', '42': 'PA', '44': 'RI',
    '45': 'SC', '46': 'SD', '47': 'TN', '48': 'TX', '49': 'UT',
    '50': 'VT', '51': 'VA', '53': 'WA', '54': 'WV', '55': 'WI',
    '56': 'WY', '60': 'AS', '66': 'GU', '69': 'MP', '72': 'PR',
    '78': 'VI'
}

INPUT_PATH = Path(__file__).parent / "../../../src/data/input/us-city-place-names.csv"
OUTPUT_PATH = Path(__file__).parent / "../../../src/data/input/city-names.parquet"



table = csv.read_csv(
    INPUT_PATH,
    read_options=csv.ReadOptions(encoding="cp1252"),
)

state_abbr = [
    None if state_id is None else fips_to_abbr.get(f"{state_id:02d}", str(state_id))
    for state_id in table["state_id"].to_pylist()
]
label = pc.binary_join_element_wise(
    table["city"], pa.array(state_abbr, type=pa.string()), ", ",
    null_handling="skip"
)
table = table.append_column("label", label)
parquet.write_table(table, OUTPUT_PATH, compression="snappy")

