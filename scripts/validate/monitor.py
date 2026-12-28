"""Optional read-only check of the seven official evidence documents including the two authentication references."""
import hashlib
import sys
from urllib.request import Request, urlopen

from check import check_data, read, require, validate
from research import verify


def inspect(source):
    request = Request(source["url"], headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=20) as response:
        require(response.geturl() == source["url"], "Unexpected redirect")
        body = response.read(16 * 1024 * 1024 + 1)
    require(body.startswith(b"%PDF") and len(body) <= 16 * 1024 * 1024, "Unexpected document")
    return hashlib.sha256(body).hexdigest() == source["sha256"]


def main():
    verify(read, validate, require, *check_data())
    failed = False
    for source in read("research/sources.json") + read("research/authentication.json"):
        try:
            status = "match" if inspect(source) else "changed"
        except (OSError, ValueError) as exc:
            status = "unavailable: " + str(exc)
        print(source["id"], status)
        failed |= status != "match"
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
