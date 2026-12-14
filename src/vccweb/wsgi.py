import os
from vccweb.cli import SampleData, create_app

DATAFILE = os.environ.get("VCCWEB_DATAFILE", "data/samples.csv")
PASSWORD = os.environ.get("VCCWEB_PASSWORD", "12345")

with open(DATAFILE) as f:
    data = SampleData.from_csv(f)

app = create_app(data, PASSWORD)
