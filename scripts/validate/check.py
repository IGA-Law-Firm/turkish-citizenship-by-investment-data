"""Offline checks for the pinned index. Fail closed on unknown schema keywords."""
import csv
import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/export"))
from build import RIGHTS, COLLECTIONS, RESEARCH, SOURCE, TITLE, VERSION
import research

def require(condition, message):
    if not condition:
        raise ValueError(message)

def read(name):
    return json.loads((ROOT/name).read_text(encoding="utf-8"))

def validate(value, spec, label):
    """Implement the exact JSON Schema vocabulary used by the two index schemas."""
    allowed = {"$schema","type","properties","required","additionalProperties","items",
               "uniqueItems","minItems","minLength","pattern","format","const","enum"}
    require(not set(spec)-allowed, "Unknown schema keyword: "+label)
    if "enum" in spec:
        require(value in spec["enum"], label)
    if "const" in spec:
        require(value == spec["const"],label)
    kind = {str:"string",list:"array",dict:"object",type(None):"null"}.get(type(value))
    types = spec.get("type",[kind])
    require(kind in ([types] if isinstance(types,str) else types),label)
    if kind == "object":
        require(set(spec["required"]) <= set(value),label)
        if spec["additionalProperties"] is False:
            require(set(value) <= set(spec["properties"]),label)
        for key, child in value.items():
            validate(child,spec["properties"][key],label+"."+key)
    if kind == "array":
        require(len(value)>=spec.get("minItems",0),label)
        if spec.get("uniqueItems"):
            require(len(set(value))==len(value),label)
        for item in value:
            validate(item,spec["items"],label)
    if kind == "string":
        require(len(value)>=spec.get("minLength",0),label)
        require(re.search(spec.get("pattern",""),value),label)
        if spec.get("format")=="date":
            require(date.fromisoformat(value).isoformat()==value and value<="2026-12-28",label)
        if spec.get("format")=="uri":
            url = urlsplit(value)
            require(url.hostname and not url.username and not re.search(r"\s",value),label)
        require(spec.get("format") in (None,"date","uri"),label)

def check_data():
    ids, sources = {}, {}
    tables = read("metadata/csvw/tables.json")
    require(tables["@context"]=="http://www.w3.org/ns/csvw" and len(tables["tables"])==8,"CSVW")
    for name, table in zip(COLLECTIONS, tables["tables"]):
        ref = name == COLLECTIONS[-1]
        rows = read("data/"+name+".json")
        schema = read("schemas/"+("sources" if ref else "records")+".json")
        validate(rows,schema,name)
        keys = list(schema["items"]["properties"])
        require(table["url"]=="../../data/"+name+".csv" and table["tableSchema"]["primaryKey"]==keys[0],"CSVW URL or key")
        columns = table["tableSchema"]["columns"]
        require([c["name"] for c in columns]==keys,"CSVW columns")
        for col in columns:
            require(col["datatype"]==("date" if col["name"] in ("last_source_checked","record_publication_date") else "string"),"CSVW type")
        with (ROOT/("data/"+name+".csv")).open(encoding="utf-8",newline="") as stream:
            reader = csv.DictReader(stream)
            require(reader.fieldnames==keys,"CSV header")
            csv_rows = list(reader)
        require(len(rows)==len(csv_rows),"CSV count")
        for row, line in zip(rows,csv_rows):
            fields = {k:json.dumps(v) if isinstance(v,list) else v or "" for k,v in row.items()}
            require(fields==line,"CSV mismatch")
            rid = row[keys[0]]
            target = sources if ref else ids
            require(rid not in target,"Duplicate "+rid)
            target[rid] = row
            if not ref:
                fragment = urlsplit(row["website_record_url"]).fragment
                prefix = "property-costs-and-taxes" if rid=="pension-fee-exclusion" else row["source_dataset_id"]
                require(row["dataset_id"]==name and fragment in (rid,prefix+"--"+rid),rid)
    require(len(ids)==101 and len(sources)==47,"Snapshot counts")
    modules = read("documentation/research-modules/membership.json")
    require(len(modules)==14 and sorted(k for v in modules.values() for k in v)==sorted(ids),"Module coverage")
    for rid,row in ids.items():
        require(rid in modules[row["research_module"]],rid)
        require(set(row["source_ids"])<=set(sources),rid)
    for sid, source in sources.items():
        require(source["related_record_ids"]==sorted(k for k,v in ids.items() if sid in v["source_ids"]),sid)
    return ids, sources

def check_reviews(records, sources):
    reviews = read("metadata/source-review/records.json")
    access = read("metadata/source-review/access.json")
    refs = read("metadata/source-review/supplementary-references.json")
    require(all(row["last_source_checked"] for row in records.values()),"Missing check date")
    require(len(reviews)==8 and len({r["record_id"] for r in reviews})==8,"Review count")
    require({r["record_id"] for r in reviews}=={k for k,v in records.items() if v["last_source_checked"]>"2026-12-22"},"Review coverage")
    for review in reviews:
        record = records[review["record_id"]]
        require(review["source_ids"]==record["source_ids"],"Review references")
        require(record["last_source_checked"]==review["source_review_date"]=="2026-12-27","Review dates")
        require(review["scope"] and review["status"] in {"implementation-conflict","archived-procedure-checked","provisions-checked","official-excerpts-checked"},"Review scope")
    require(len(access)==len(sources) and {a["source_id"] for a in access}==set(sources),"Source checks")
    for item in access:
        require(item["checked_on"]=="2026-12-27","Access date")
        expected = "http-retrieved" if item["http_status"]==200 else "web-reader-retrieved" if item["web_reader"] in ("text/html","application/pdf") else "recheck-required"
        require(item["availability"]==expected,"Availability")
    require(len(refs)==4 and len({ref["id"] for ref in refs})==4,"Supplementary references")
    for ref in refs:
        require(ref["url"].startswith("https://") and set(ref["related_record_ids"])<=set(records),"Reference scope")
        require(date.fromisoformat(ref["publication_date"])<=date.fromisoformat(ref["checked_on"]),"Reference chronology")
    return sorted(r["record_id"] for r in reviews)

def check_metadata():
    package = read("datapackage.json")
    dcat = read("metadata/dcat/dataset.json")
    code = read("codemeta.json")
    files = {"data/"+n+"."+f for n in COLLECTIONS for f in ("json","csv")}
    files.update("research/"+name+".json" for name in RESEARCH)
    require({r["path"] for r in package["resources"]}==files and len(package["resources"])==len(files),"Resources")
    require({r["dcat:downloadURL"]["@id"] for r in dcat["dcat:distribution"]}==files,"DCAT files")
    identity = read("metadata/identity.json")
    institution_url = "https://igalawfirm.com/en/"
    require(set(identity)=={"institution","institution_url","profile","dataset_creator","dataset_reviewer","resources"}, "Identity fields")
    require(identity["institution"] == identity["dataset_creator"] == "IGA Law Firm", "Identity")
    require(identity["institution_url"] == institution_url and identity["dataset_reviewer"] == "Irmak Gürer Aksöz", "Review status")
    profile = identity["profile"]
    require(set(profile) == {"name", "role", "profile_url", "published_guide"}, "Public profile fields")
    require(profile["name"] == "Irmak Gürer Aksöz" and profile["role"] == "Founding Attorney", "Profile")
    require(profile["profile_url"] == institution_url + "team/irmak-gurer-aksoz/", "Profile link")
    require(profile["published_guide"] == identity["resources"]["property_guide"], "Guide attribution")
    expected_resources = {
        "legal_index": "legal-data-center/#ldc-open-data",
        "programme": "turkish-citizenship-by-investment/",
        "representation": "turkish-citizenship-by-investment-lawyer/",
        "property_guide": "blog/turkish-citizenship-by-real-estate-investment-2025-complete-guide/",
        "purchase_sequence": "blog/buy-property-turkey-citizenship-decision-sequence/",
        "purchase_reconciliation": "legal-practice-insights/#pi-019",
        "payment_evidence": "legal-practice-insights/#pi-026",
    }
    require(identity["resources"] == {k:institution_url+v for k,v in expected_resources.items()}, "Resource origins")
    require(code["creator"] == {"@type":"Organization","name":"IGA Law Firm","url":institution_url}, "Institution")
    require(dcat["dct:creator"] == {"@id":institution_url}, "DCAT institution")
    require(package["contributors"] == [{"title":"IGA Law Firm","role":"author","path":institution_url}], "Contributors")
    require(package["rights"] == RIGHTS and dcat["dct:rights"] == {"@id": RIGHTS}, "Dataset rights")
    require(code["usageInfo"] == "RIGHTS.md", "Usage terms")
    require(all(row["dct:rights"] == {"@id": RIGHTS} for row in dcat["dcat:distribution"]), "Distribution rights")
    for resource in package["resources"]:
        require(resource["rights"] == RIGHTS, "Resource rights")
        if resource["path"].startswith("research/"):
            require(resource["schema"] == "schemas/"+resource["name"]+".json", "Schema path")
            read(resource["schema"])
    require(dcat["@type"]=="dcat:Dataset" and code["@type"]=="Dataset","Dataset type")
    require(dcat["dct:title"]==package["title"]==code["name"]==TITLE,"Title")
    require(dcat["dcat:version"]==package["version"]==code["version"]==VERSION,"Version")
    require(dcat["dct:source"]["@id"]==code["isBasedOn"]==package["sources"][0]["path"]==SOURCE,"Source")
    citation = (ROOT/"CITATION.cff").read_text()
    require(citation.splitlines() == [
        "cff-version: 1.2.0",
        'message: "Cite this dataset with its version and the original IGA Legal Data Center record index."',
        'title: "' + TITLE + '"', "type: dataset", "authors:", '  - name: "IGA Law Firm"',
        'version: "' + VERSION + '"', "date-released: 2026-12-28",
        'doi: "10.5281/zenodo.25723948"', 'url: "https://github.com/IGA-Law-Firm/turkish-citizenship-by-investment-data"'
    ], "Release citation fields")
    zenodo = read(".zenodo.json")
    require(set(zenodo) == {"title", "version", "creators", "description", "access_right",
                            "language", "upload_type", "keywords", "related_identifiers"}, "Archive fields")
    require(zenodo["title"] == TITLE and zenodo["version"] == VERSION, "Archive identity")
    require(zenodo["creators"] == [{"name": "IGA Law Firm"}], "Archive creators")
    require(zenodo["upload_type"] == "dataset" and zenodo["language"] == "eng", "Archive type")
    require(zenodo["description"] and zenodo["keywords"] and zenodo["access_right"] == "open", "Archive scope")
    require("CC BY 4.0" in zenodo["description"] and "MIT" in zenodo["description"]
            and "Professional identifiers" in zenodo["description"], "Archive rights")
    require(zenodo["related_identifiers"] == [
        {"identifier": SOURCE, "relation": "isDerivedFrom", "resource_type": "dataset"},
        {"identifier": "https://github.com/IGA-Law-Firm/turkish-citizenship-by-investment-data/releases/tag/v0.3.0",
         "relation": "isSupplementTo", "resource_type": "dataset"}], "Archive identifiers")

def check_rights(paths, scope):
    require(set(scope["files"]) == set(paths) | {"SHA256SUMS", "release-manifest.json"}, "Rights coverage")
    require(scope["files"]["metadata/identity.json"] == "excluded", "Professional identifiers")
    for path, grant in scope["files"].items():
        if path.endswith(".py"):
            require(grant == "MIT", "Code scope")
        elif path.startswith(("research/", "data/", "schemas/", "documentation/")):
            require(grant == "CC-BY-4.0", "Research scope")
    require(scope == read(RIGHTS) and paths[RIGHTS] == "2e0e9da5a416f363ae79520b9a20f706a1d0b74be26f43bdf1d62b85220a5dcf", "Approved rights map")
    require(paths["LICENSE"] == "b073732642f4cef0ec4641606e8eb6e2b9471da7a5246d831b9195b035cbe933" and paths["LICENSE-MIT.md"] == "7d9bac713fbc084063071e600e1187ca2f2b1edb135324ed320272f3dfb859ad", "Licence notices")
    require(paths["RIGHTS.md"] == "9025e444331df3727e9d5089f7bed8f2db3e30a95dc183e45da8b59f3d51c7be", "Rights statement")


def check_profile_privacy(text, name=None):
    forbidden = ("registry_name", "registration_basis", "name_match_basis", "izmir_bar", "avukatarama")
    require(not any(key in text.casefold() for key in forbidden), "Private registration details")
    if name == "README.md":
        # Only the two public credentials supplied for the founding attorney.
        for line in ("- İzmir Bar Association Registration No.: 14900",
                     "- Union of Turkish Bar Associations Registration No.: 154273"):
            require(text.splitlines().count(line) == 1, "Public registration details")
            text = text.replace(line, "", 1)
    require(not re.search(r"(?i)(?:bar number|registration (?:number|no\.?)|sicil|tbb).{0,20}\d{4,}", text),
            "Registration number")


def scan():
    deny = re.compile(r"(?i)sardag|ketenci|ralegal|gkconsultation|BEGIN [A-Z ]*PRIVATE KEY|gh[pousr]_[A-Za-z0-9]{20,}|(?:AKIA|ASIA)[A-Z0-9]{16}|\b(?:secret|password|api[_-]?key)\s*[:=]\s*\S+|\b\d{11}\b|\bTR\d{24}\b|[\w.+-]+@[\w.-]+\.[a-z]{2,}")
    paths = {}
    for path in sorted(ROOT.rglob("*")):
        name = path.relative_to(ROOT).as_posix()
        if name.startswith(".git/") or path.is_dir() or name in (".git","SHA256SUMS","release-manifest.json"):
            continue
        require(not path.is_symlink() and (path.suffix in {".md",".json",".csv",".py",".cff",".yml",".yaml"} or name in ("LICENSE",".gitignore")),name)
        data = path.read_bytes()
        if name!="scripts/validate/check.py":
            check_profile_privacy(data.decode("utf-8"), name)
            require(not deny.search(data.decode("utf-8")),name)
        paths[name] = hashlib.sha256(data).hexdigest()
    return paths

def main():
    records, sources = check_data()
    reviewed = check_reviews(records, sources)
    check_metadata()
    evidence = research.verify(read, validate, require, records, sources)
    files = scan()
    check_rights(files, read(RIGHTS))
    manifest = dict(version=VERSION,source=SOURCE,source_version="4.0.0",
        source_sha256=read("scripts/export/inputs.json")["record-index.json"],
        export_date="2026-12-27",collection_count=8,module_count=14,record_count=len(records),
        reference_count=len(sources),supplementary_reference_count=4,changed_record_ids=reviewed,
        research=evidence, prior_candidate="0.3.0-dev.5",
        prior_archive_sha256="9b43eb48ed7058e85c92701ed76644f8cdb1dd63a037dcaf5f3711404b9e01ac",
        base_commit="135a3a7d69aab3bfe1fe38c52341299f52f5723b", legal_approval="review-completed",rights_approval="owner-approved-scoped",release_status="public-release",
        owner_approved_baseline="0.3.0-dev.5", profile_sharing="owner-approved-guide-credit-and-public-profile",
        release_date="2026-12-28",doi="10.5281/zenodo.25723948",validation="offline validator; see source review for separate document and access checks",files=files)
    if sys.argv[1:]==["--prepare"]:
        (ROOT/"release-manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    require(read("release-manifest.json")==manifest,"Manifest mismatch")
    files["release-manifest.json"]=hashlib.sha256((ROOT/"release-manifest.json").read_bytes()).hexdigest()
    sums = "".join(digest+"  "+name+"\n" for name,digest in sorted(files.items()))
    if sys.argv[1:]==["--prepare"]:
        (ROOT/"SHA256SUMS").write_text(sums)
    require((ROOT/"SHA256SUMS").read_text()==sums,"Checksum mismatch")
    print("Research checks:", evidence)
    print("Verified 101 entries, 47 references, 14 modules, 8 collections and",len(files),"file hashes.")

if __name__=="__main__":
    main()
