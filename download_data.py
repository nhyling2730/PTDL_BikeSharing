"""Download official UCI Bike Sharing archive; fall back to public GitHub mirror of UCI day.csv."""
from pathlib import Path
from urllib.request import urlopen, Request
from io import BytesIO
import zipfile

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "raw" / "day.csv"
URLS = [
    "https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip",
    "https://archive.ics.uci.edu/ml/machine-learning-databases/00275/Bike-Sharing-Dataset.zip",
]
MIRROR = "https://raw.githubusercontent.com/udacity/deep-learning/master/first-neural-network/Bike-Sharing-Dataset/day.csv"

def download_dataset():
    if DATA.exists():
        print("Da co du lieu:", DATA)
        return DATA
    DATA.parent.mkdir(parents=True, exist_ok=True)
    for url in URLS:
        try:
            print("Dang tai tu UCI:", url)
            with urlopen(Request(url, headers={"User-Agent":"Mozilla/5.0"}), timeout=30) as resp:
                payload=resp.read()
            with zipfile.ZipFile(BytesIO(payload)) as z:
                data=z.read("day.csv")
            DATA.write_bytes(data)
            print("Da tai UCI day.csv:", len(data), "bytes")
            return DATA
        except Exception as exc:
            print("Nguon UCI chua tai duoc:", str(exc)[:150])
    print("Dang tai ban sao day.csv tu Udacity GitHub...")
    with urlopen(Request(MIRROR,headers={"User-Agent":"Mozilla/5.0"}),timeout=30) as resp:
        data=resp.read()
    DATA.write_bytes(data)
    print("Da tai ban sao, nguon goc UCI:",len(data),"bytes")
    return DATA

if __name__ == "__main__":
    download_dataset()
