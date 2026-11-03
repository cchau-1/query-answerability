"""Download the exact official source used in the kickoff package."""
import pathlib, urllib.request
path=pathlib.Path('data/raw/dev_v2.1.json.gz');path.parent.mkdir(parents=True,exist_ok=True)
url='https://msmarco.z22.web.core.windows.net/msmarco/dev_v2.1.json.gz'
if not path.exists():
    temp=path.with_suffix('.part');urllib.request.urlretrieve(url,temp);temp.replace(path)
print(path)
