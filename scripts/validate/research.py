"""Validate proposed findings against the pinned index and primary documents."""
from urllib.parse import urlsplit
from build import VERSION
import decision


def unique(rows, key):
    result = {row[key]: row for row in rows}
    if len(result) != len(rows):
        raise ValueError("Duplicate " + key)
    return result


def check_example(case, minimum):
    properties = case["properties"]
    if len(properties) < 2 or case["research_id"] != "evidence-cap":
        raise ValueError("Multiple purchase example required")
    confirmed = sum(min(int(p["ttb"]), int(p["dab"])) for p in properties)
    meets = min(confirmed, int(case["paid"]), int(case["declared"])) >= minimum
    if case["confirmed"] != str(confirmed) or case["amount_test"] != ("met" if meets else "shortfall"):
        raise ValueError("Amount test mismatch: " + case["id"])


def verify(read, validate, require, records, references):
    def table(name, key):
        rows = read("research/" + name + ".json")
        validate(rows, read("schemas/research-" + name + ".json"), name)
        return unique(rows, key)

    sources = table("sources", "id")
    findings = table("findings", "record_id")
    routes = table("routes", "record_id")
    examples = table("examples", "id")
    used = {"reg-current"}
    for sid, source in sources.items():
        original = urlsplit(references[sid]["source_url"])
        url = urlsplit(source["url"])
        require(url.scheme == "https" and url.netloc in {"www.tkgm.gov.tr", "www.mevzuat.gov.tr", "nvi.gov.tr"}, sid)
        expected_path = original.path
        if sid == "official-9933f465903b9bb6":
            expected_path = original.path.replace(".htm", ".pdf")
        require(url.path == expected_path and not url.query and not url.fragment, sid)
        require(not source["document_date"] or source["document_date"] <= source["checked_on"], sid)
    for rid, finding in findings.items():
        require(rid not in records, rid)
        for ref in finding["related_record_ids"]:
            original = records[ref]
            for key in ("research_module", "dataset_id", "website_record_url", "topic"):
                require(finding[key] == original[key], rid + " " + key)
        cross_route = finding["research_module"] == "route-comparison" and rid != "evidence-threshold"
        require(finding["investment_route"] == ("all-investment-routes" if cross_route else "real-estate"), rid)
        if rid == "evidence-compliance":
            require(finding["information_status"] == "unresolved", rid)
            require([(link["source_id"], link["locator"]) for link in finding["legal_basis"]] == [
                ("official-00848c50a85242f1", "Art. 8(1)–(2)"),
                ("official-9933f465903b9bb6", "Art. 31(1) and Art. 32(1)"),
                ("reg-current", "Art. 57(1)–(2) and Art. 58(1)–(2)"),
            ], rid)
        checked = finding["last_source_checked"]
        start, end = finding["effective_from"], finding["effective_to"]
        require(not start or start <= checked, rid)
        require(not end or (start and start <= end), rid)
        for link in finding["legal_basis"]:
            sid = link["source_id"]
            require(sources[sid]["checked_on"] <= checked, rid)
            article = sources[sid]["type"] in {"law", "regulation", "administrative-instruction"}
            require(link["locator"].startswith("Art. " if article else ("p. ", "pp. ")), rid)
            used.add(sid)
    require(used == set(sources), "Unused or missing primary source")
    expected = {key for key in records if key.startswith("route-") and key != "route-fx-operation"}
    require(set(routes) == expected, "Route coverage")
    require({row["article"] for row in routes.values()} == {"20(2)(" + letter + ")" for letter in "abcçdef"}, "Article coverage")
    for key, row in routes.items():
        employment = key == "route-employment"
        require(row["unit"] == ("jobs" if employment else "USD or equivalent foreign currency"), key)
        minimum = "50" if employment else ("400000" if key == "route-real-estate" else "500000")
        require(row["minimum"] == minimum, key)
    for case in examples.values():
        require(case["research_id"] in findings, "Unlinked example")
        check_example(case, int(routes["route-real-estate"]["minimum"]))
    cases = table("decision-cases", "id")
    require(all(set(ids) <= set(findings) for ids in decision.RULES.values()), "Decision evidence")
    for case in cases.values():
        require(len(case["properties"]) == 2, "Two hypothetical properties")
        result = decision.evaluate(case, int(routes["route-real-estate"]["minimum"]))
        require(result["status"] == case["expected_status"], case["id"])
    provenance = read("research/provenance.json")
    validate(provenance, read("schemas/research-provenance.json"), "provenance")
    expected = [(rid, link["source_id"], link["locator"], f["related_record_ids"][0])
                for rid, f in findings.items() for link in f["legal_basis"]]
    expected.extend((rid, "reg-current", "Art. "+row["article"], rid) for rid, row in routes.items())
    actual = [(r["record_id"],r["source_id"],r["locator"],r["index_id"]) for r in provenance]
    require(actual == expected and len(set(actual)) == len(actual), "Provenance coverage")
    for row in provenance:
        source = sources[row["source_id"]]
        require(row["url"] == source["url"] and row["sha256"] == source["sha256"], "Document fingerprint")
        require(row["source_type"] == source["type"] and row["source_checked_on"] == "2026-12-28", "Source edition")
        if row["record_id"] in findings:
            require(findings[row["record_id"]]["last_source_checked"] <= row["source_checked_on"], "Evidence date")
        require(row["citation_key"] == row["record_id"]+"@"+VERSION, "Citation key")
    authentication = table("authentication", "id")
    expected = {
        "population-regulation-pdf": (
            "step2-nvi-authentication", "https://www.mevzuat.gov.tr/MevzuatMetin/21.5.2505.pdf",
            "ab01645f71ac4a387fc1632196f5891ca6d3e7966e66e1c7459bc6889a8a1a7a",
            "Art. 59(1)–(3), PDF p. 20"),
        "mfa-non-apostille": (
            "step2-lb-mfa", "https://www.mfa.gov.tr/site_media/html/tasdik--bilgilendirme.pdf",
            "0bb11a1a9520b14ceffa7253a0a2dc3fe6b7ec52b9d7e93499b81d256de2f4ac",
            "PDF pp. 5–7"),
    }
    require(set(authentication) == set(expected), "Authentication coverage")
    for key, row in authentication.items():
        fields = ("historical_reference", "url", "sha256", "locator")
        require(tuple(row[f] for f in fields) == expected[key], key + " source")
        reference = references[row["historical_reference"]]
        require(row["related_record_ids"] == reference["related_record_ids"], key + " scope")
        require(row["checked_on"] == "2026-12-28", key + " review date")
    lebanon = authentication["mfa-non-apostille"]
    require(lebanon["scope"].startswith("Use in Türkiye only."), "Türkiye scope")
    require(lebanon["exclusions"] == "Lebanese domestic pre-certification steps and document-specific acceptance are excluded.", "Lebanon exclusion")
    return dict(authentication_sources=len(authentication), provenance_links=len(provenance), decision_cases=len(cases),
                findings=len(findings), primary_documents=len(sources), routes=len(routes),
                hypothetical_examples=len(examples))
