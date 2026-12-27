# Turkish Citizenship by Investment and Real Estate Legal Data

Open legal research and structured data on Turkish citizenship by investment, real estate investment, and investor residence permits. Maintained by IGA Law Firm.

This repository contains an English research index derived from the [IGA Legal Data Center](https://igalawfirm.com/en/legal-data-center/#ldc-open-data). The first candidate covers 101 records in 14 research modules and 47 official source links. Standalone residence permit research is outside this version. Follow the record links for context and check applicable law before acting.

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

Read [the dictionary](DATA_DICTIONARY.md) and [rights statement](RIGHTS.md). Each JSON array in `data/` has a CSV counterpart. Join on `record_id`; use the reference table to locate source links. The [coverage map](documentation/data-coverage/collections.md) distinguishes records from reference pointers. The [methodology](METHODOLOGY.md) describes selection and reproducibility.

Run `python3 scripts/validate/check.py` and `python3 -m unittest discover tests`. Run `python3 scripts/export/build.py PATH_TO_LDC_DISTRIBUTION` on a clean working copy to reproduce the export from the pinned original files. Use [the source citation](CITATION.cff) for the original index. See [limitations](LIMITATIONS.md) before reuse.

The [source review](documentation/source-review.md) documents eight new evidence checks, five links requiring a fresh access check and the secure payment discrepancy. The research release requires documented approval. Source version 4.0.0 is independent of candidate version 0.2.0. See the [manifest](release-manifest.json) and [checksums](SHA256SUMS).
