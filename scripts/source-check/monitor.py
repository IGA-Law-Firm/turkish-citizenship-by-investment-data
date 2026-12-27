"""Optional read-only availability check. Keep output outside the repository."""
import json
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

root=Path(__file__).resolve().parents[2]
sources=json.loads((root/"data/legal-sources-authorities.json").read_text())
for source in sources:
    url=source["source_url"]
    if urlsplit(url).scheme!="https":
        raise ValueError("HTTPS required")
    try:
        with urlopen(Request(url,method="HEAD"),timeout=8) as response:
            result="reachable" if response.status==200 else "inspect"
    except HTTPError as error:
        result="recheck "+str(error.code) if error.code in (404,410) else "inconclusive "+str(error.code)
    except (URLError,TimeoutError):
        result="network inconclusive"
    print(source["source_id"],result)
