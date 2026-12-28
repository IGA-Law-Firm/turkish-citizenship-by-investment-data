"""Export the approved index fields only. No network or production writes."""
import csv
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RIGHTS = "metadata/rights-scope.json"
VERSION = "0.3.0"
TITLE = "Turkish Citizenship by Investment and Real Estate Legal Data"
SOURCE = "https://igalawfirm.com/datasets/ldc-3/4.0.0/record-index.json"
RESEARCH = ("findings", "sources", "routes", "examples", "provenance", "decision-cases", "authentication")
COLLECTIONS = [
    "citizenship-investment-routes", "real-estate-citizenship-eligibility",
    "property-payment-transaction-rules", "investment-costs-taxes",
    "citizenship-documentation", "legal-change-tracker",
    "citizenship-real-estate-statistics", "legal-sources-authorities",
]
CLUSTERS = {
    "citizenship-investment-requirements": 0, "investment-route-comparison": 0,
    "citizenship-investment-intelligence": 0, "citizenship-property-eligibility": 1,
    "multiple-property-citizenship": 1, "real-estate-investment-intelligence": 2,
    "property-costs-and-taxes": 3, "citizenship-application-documents": 4,
    "apostille-by-country": 4, "chinese-investor-requirements": 4,
    "citizenship-legal-changes": 5, "citizenship-statistics": 6,
}
OVERRIDES = {
    "route-fx-operation": 2, "dab-payment": 2, "valuation-confirmation": 2,
    "ttb-electronic-delivery": 2, "valuation-exceptions": 2,
    "noncitizenship-valuation-scope": 2, "poa-property": 2,
    "pension-fee-exclusion": 3, "investment-citizenship-application-stages": 4,
}

def write_json(name, data):
    path = ROOT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def read_source(folder):
    pins = json.loads((ROOT / "scripts/export/inputs.json").read_text())
    for name, digest in pins.items():
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest:
            raise ValueError("Unapproved source snapshot: " + name)
    index = json.loads((folder / "record-index.json").read_text())
    rights = json.loads((folder / "rights.json").read_text())
    if rights["license"] != index["license"] or index["version"] != "4.0.0":
        raise ValueError("Rights or version mismatch")
    membership = {}
    for group in json.loads((folder / "topic-navigation.json").read_text())["topics"]:
        for rid in group["recordIds"]:
            if rid in membership:
                raise ValueError("Ambiguous primary topic: " + rid)
            membership[rid] = group["id"]
    with (folder / "record-index.csv").open(encoding="utf-8") as stream:
        rows = {r["recordId"]: r for r in csv.DictReader(stream) if r["language"] == "en"}
    groups = {name: [] for name in COLLECTIONS}
    sources = {}
    reviews = json.loads((ROOT / "metadata/source-review/records.json").read_text())
    dates = {entry["record_id"]: entry["source_review_date"] for entry in reviews}
    for a in sorted(index["records"], key=lambda r: r["recordId"]):
        if a["language"] != "en":
            continue
        rid = a["recordId"]
        csv_row = rows.pop(rid)
        refs = a["officialSourceReferences"]
        if json.loads(csv_row.pop("officialSourceReferences")) != refs or any(
            csv_row[k] != (a[k] or "") for k in rights["licensedFields"]
        ):
            raise ValueError("CSV conflict: " + rid)
        dataset = COLLECTIONS[OVERRIDES.get(rid, CLUSTERS[a["sourceDatasetId"]])]
        for ref in refs:
            key = ref["id"]
            source = sources.setdefault(key, dict(source_id=key, source_url=ref["url"], related_record_ids=[]))
            if source["source_url"] != ref["url"]:
                raise ValueError("Source conflict: " + key)
            source["related_record_ids"].append(rid)
        groups[dataset].append(dict(
            record_id=rid, dataset_id=dataset, research_module=membership.pop(rid),
            topic=a["recordTitle"], jurisdiction="TR", language="en",
            source_dataset_id=a["sourceDatasetId"], source_ids=sorted(r["id"] for r in refs),
            website_record_url=a["canonicalSourceUrl"], last_source_checked=a["verificationDate"] or dates.pop(rid),
            record_publication_date=a["recordPublicationDate"] or None, record_version=a["recordVersion"] or None,
            dataset_version=a["version"], rights_status="index-metadata-only",
            legal_review_status="unconfirmed-for-release", information_status="index-only"))
    if rows or membership or dates:
        raise ValueError("Unmatched source rows or memberships")
    groups[COLLECTIONS[-1]] = [sources[k] for k in sorted(sources)]
    return groups

def export(groups):
    resources = []
    tables = []
    distributions = []
    modules = defaultdict(list)
    coverage = ["# Collections", "", "Counts refer to index entries, except for the final reference table.", ""]
    for name, rows in groups.items():
        coverage.append(f"- {name} — {len(rows)}")
        for row in rows:
            if "record_id" in row:
                modules[row["research_module"]].append(row["record_id"])
        for fmt in ("json", "csv"):
            path = f"data/{name}.{fmt}"
            media = "application/json" if fmt == "json" else "text/csv"
            resources.append(dict(name=f"{name}-{fmt}", path=path, format=fmt, mediatype=media))
            distributions.append({"@type":"dcat:Distribution","dcat:downloadURL":{"@id":path},"dcat:mediaType":media})
            if fmt == "json":
                write_json(path, rows)
                continue
            with (ROOT/path).open("w",encoding="utf-8",newline="") as stream:
                writer = csv.DictWriter(stream,fieldnames=rows[0].keys(),lineterminator="\n")
                writer.writeheader()
                for row in rows:
                    writer.writerow({k:json.dumps(v) if isinstance(v,list) else v for k,v in row.items()})
            columns = [dict(name=k,datatype="date" if k in ("last_source_checked","record_publication_date") else "string")
                       for k in rows[0]]
            tables.append(dict(url="../../"+path,tableSchema=dict(columns=columns,primaryKey=columns[0]["name"])))
    for name in RESEARCH:
        path = f"research/{name}.json"
        resources.append(dict(name=f"research-{name}", path=path, format="json", mediatype="application/json",
                              schema=f"schemas/research-{name}.json"))
        distributions.append({"@type":"dcat:Distribution","dcat:downloadURL":{"@id":path},"dcat:mediaType":"application/json"})
    for resource in resources:
        resource["rights"] = RIGHTS
    for distribution in distributions:
        distribution["dct:rights"] = {"@id": RIGHTS}
    identity = json.loads((ROOT/"metadata/identity.json").read_text())
    write_json("metadata/csvw/tables.json",{"@context":"http://www.w3.org/ns/csvw","tables":tables})
    write_json("metadata/dcat/dataset.json",{"@context":{"dcat":"http://www.w3.org/ns/dcat#","dct":"http://purl.org/dc/terms/"},
        "@type":"dcat:Dataset","dct:rights":{"@id":RIGHTS},"dct:title":TITLE,"dct:source":{"@id":SOURCE},"dcat:version":VERSION,"dct:creator":{"@id":identity["institution_url"]},"dcat:distribution":distributions})
    write_json("datapackage.json",dict(name="turkish-citizenship-investment-data",title=TITLE,version=VERSION, rights=RIGHTS,
        contributors=[dict(title=identity["institution"],role="author",path=identity["institution_url"])],
        resources=resources,sources=[dict(title="IGA Legal Data Center record index",path=SOURCE)]))
    write_json("codemeta.json",{"@context":"https://schema.org","@type":"Dataset","name":TITLE,"version":VERSION,
        "usageInfo":"RIGHTS.md","isBasedOn":SOURCE,"inLanguage":"en","creator":{"@type":"Organization","name":"IGA Law Firm","url":identity["institution_url"]},"description":"An English legal research index and evidence notes on Turkish citizenship by investment."})
    write_json("documentation/research-modules/membership.json",{k:sorted(v) for k,v in sorted(modules.items())})
    (ROOT/"documentation/data-coverage").mkdir(parents=True,exist_ok=True)
    (ROOT/"documentation/data-coverage/collections.md").write_text("\n".join(coverage)+"\n")

if __name__ == "__main__":
    export(read_source(Path(sys.argv[1])))
