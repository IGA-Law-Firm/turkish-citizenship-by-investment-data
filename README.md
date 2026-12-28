# Turkish Citizenship by Investment and Real Estate Legal Data

Open legal research and structured data on Turkish citizenship by investment and real estate transactions.

This English research index draws on the [IGA Legal Data Center](https://igalawfirm.com/en/legal-data-center/#ldc-open-data). Version 0.3.0 builds on the 0.2.0 index with 101 records in 14 research modules and 47 original source links. Follow the record links for context and check applicable law before acting.

## Maintainers and Legal Review

This research dataset is maintained by [IGA Law Firm](https://igalawfirm.com/en/), a Turkish law firm focusing on citizenship by investment, real estate investment and related legal procedures.

### Irmak Gürer Aksöz — Founding Attorney

- İzmir Bar Association Registration No.: 14900
- Union of Turkish Bar Associations Registration No.: 154273
- Role: Founding Attorney and Legal Reviewer
- [Professional Profile](https://igalawfirm.com/en/team/irmak-gurer-aksoz/)

### Related Legal Research and Resources

- [Turkish Citizenship by Investment](https://igalawfirm.com/en/turkish-citizenship-by-investment/)
- [Turkish Citizenship by Real Estate Investment](https://igalawfirm.com/en/blog/turkish-citizenship-by-real-estate-investment-2025-complete-guide/)
- [Turkish Citizenship by Bank Deposit](https://igalawfirm.com/en/blog/turkish-citizenship-by-bank-deposit-2025-complete-and-detailed-process-guide/)
- [Real Estate Legal Due Diligence](https://igalawfirm.com/en/igalawrealestateduediligence/)
- [Citizenship Application Requirements](https://igalawfirm.com/en/turkish-citizenship-by-investment/#documents-title)
- [IGA Legal Data Center](https://igalawfirm.com/en/legal-data-center/#ldc-open-data)
- [Legal Practice Insights](https://igalawfirm.com/en/legal-practice-insights/)

The dataset distinguishes statutory requirements, administrative procedures, hypothetical examples and matters requiring individual legal assessment.

## Turkish citizenship by investment

The [route comparison](research/routes.json) distinguishes seven investment and employment conditions under Article 20. The [evidence notes](research/findings.json) address Turkish citizenship by real estate investment, including ownership, purchase versus promise, registration, valuation and foreign currency documentation. The [primary documents](research/sources.json) identify the exact versions checked. The [worked examples](research/examples.json) use hypothetical amounts. The notes distinguish confirmed provisions from questions requiring individual assessment.

## What can change when the amount stays the same?

For an ordinary purchase, the two property amounts can clear the threshold while a receipt still needs attention. In the [hypothetical exercises](research/decision-cases.json), four files have the same USD 410,000 confirmation total. Only one meets all the modelled checks. The other three isolate a missing reference, the wrong receipt currency and late submission. Run `python3 -B scripts/validate/decision.py` to reproduce the results and see the supporting evidence IDs. The script accepts no transaction inputs.

Use the [provision map](research/provenance.json) to find each source, locator, document fingerprint and corresponding LDC record. The [institutional record](metadata/identity.json) links to the programme guide, property guide and practice notes. The published property guide credits Irmak Gürer Aksöz. IGA Law Firm is the dataset creator. Irmak Gürer Aksöz completed the legal and professional conduct review of this release.

The [payment workflow](documentation/source-review.md#when-the-payment-system-is-used) identifies the checks for a sale using the secure payment system. The [property compliance note](documentation/source-review.md#property-certificate-and-citizenship-decisions) distinguishes the land registry certificate from the citizenship decision.

The [authentication supplement](research/authentication.json) links the Turkish civil registration rule and the foreign ministry guidance for use in Türkiye to the original index. Domestic pre-certification steps in Lebanon are outside the review scope.

## Cite and download

[GitHub release v0.3.0](https://github.com/IGA-Law-Firm/turkish-citizenship-by-investment-data/releases/tag/v0.3.0) · [Zenodo archive and version DOI](https://doi.org/10.5281/zenodo.25723948) · [Citation instructions](documentation/citation.md)

## Browse the data

| Collection | Rows | Data |
|---|---:|---|
| Investment routes | 25 | [JSON](data/citizenship-investment-routes.json) · [CSV](data/citizenship-investment-routes.csv) |
| Property eligibility | 14 | [JSON](data/real-estate-citizenship-eligibility.json) · [CSV](data/real-estate-citizenship-eligibility.csv) |
| Payments and transactions | 12 | [JSON](data/property-payment-transaction-rules.json) · [CSV](data/property-payment-transaction-rules.csv) |
| Costs and taxes | 8 | [JSON](data/investment-costs-taxes.json) · [CSV](data/investment-costs-taxes.csv) |
| Documentation | 39 | [JSON](data/citizenship-documentation.json) · [CSV](data/citizenship-documentation.csv) |
| Legal changes | 2 | [JSON](data/legal-change-tracker.json) · [CSV](data/legal-change-tracker.csv) |
| Statistics references | 1 | [JSON](data/citizenship-real-estate-statistics.json) · [CSV](data/citizenship-real-estate-statistics.csv) |
| Source references | 47 | [JSON](data/legal-sources-authorities.json) · [CSV](data/legal-sources-authorities.csv) |

For example, find `dab-payment` in payments and transactions. Follow its `website_record_url` to the LDC entry or look up its `source_ids` in the source references table. The statistics collection points to a research record and contains no statistical series.

## Using the index

Original IGA data, research, examples, schemas and documentation use [CC BY 4.0](LICENSE). Original scripts and tests use [MIT](LICENSE-MIT.md). The [rights map](metadata/rights-scope.json) identifies the scope by file.

Read [the dictionary](DATA_DICTIONARY.md) and [rights statement](RIGHTS.md). Each JSON array in `data/` has a CSV counterpart. Join on `record_id` and use the reference table to locate source links. The [coverage map](documentation/data-coverage/collections.md) distinguishes records from reference pointers. The [methodology](METHODOLOGY.md) describes selection and reproducibility.

Run `python3 -B scripts/validate/check.py` and `python3 -B -m unittest discover tests`. Use `python3 -B scripts/validate/monitor.py` for a separate read-only fingerprint check against the seven official documents. Run `python3 scripts/export/build.py PATH_TO_LDC_DISTRIBUTION` on a clean working copy to reproduce the export from the pinned original files. Use [the repository citation](CITATION.cff) and [source citation instructions](documentation/citation.md). See [limitations](LIMITATIONS.md) before reuse.

The [source review](documentation/source-review.md) documents eight new evidence checks, a follow-up on five links and the secure payment discrepancy. Repository version 0.3.0 uses LDC version 4.0.0. See the [manifest](release-manifest.json) and [checksums](SHA256SUMS).
