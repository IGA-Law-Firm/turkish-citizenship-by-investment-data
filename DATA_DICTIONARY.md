# Research data dictionary

## Research annotations

The seven JSON tables in research/ have separate schemas in schemas/. The index fields below retain their original definitions. In findings, record_id identifies an annotation and related_record_ids joins to the index. The website URL belongs to the linked index entry. The dataset_version identifies this package. Investment_route is real-estate or all-investment-routes. Legal_question frames factual_summary. Conditions describe the scope of the proposition, exceptions qualify it and limitations identify remaining uncertainty. Competent_authority names the body responsible for that step. Required_documentation lists evidence relevant to the question, with no claim of completeness.

Each legal_basis pair joins source_id to sources.id and supplies an article or printed page locator. Source type distinguishes law, regulation, administrative-guide, administrative-instruction and circular. Document_date identifies the instrument, checked_on and last_source_checked record inspection, and sha256 identifies the checked bytes. Effective_from and effective_to are recorded only when independently established. Null means unknown or unassigned. Supersedes_record_id is null for new annotations. Legal_review_status records completion of the release review. Rights_status identifies CC BY 4.0 for original IGA material only. See RIGHTS.md for exclusions. Reviewer_id identifies the reviewer by name. Review_scope records the confirmed scope. Legal_review_date is null because the exact review date was not supplied. Information_status is research-note or unresolved for an open legal question.

The routes table joins record_id to the index. Article identifies the provision, minimum is a decimal string in the stated unit, authority identifies the certifying body and condition gives the core requirement. The examples table links research_id to a finding. Each hypothetical property has TTB and DAB amounts. Declared, paid and confirmed are aggregate whole USD strings. Amount_test is met or shortfall for the three amount checks only.

## English record index

Identifiers are case-sensitive strings. All dates use ISO 8601 calendar days. JSON null maps to a blank CSV cell. Lists in CSV use JSON arrays. Titles are source labels. Monetary and statistical units are outside the index.

| Field | Meaning |
|---|---|
| record_id | Stable LDC ID, e.g. acquisition-before-citizenship |
| dataset_id | Primary collection slug |
| research_module | LDC topic ID, e.g. valuation |
| topic | Original English title |
| language | en |
| jurisdiction | TR, the scope of the index. Foreign documents can have separate jurisdictions |
| source_dataset_id | Original LDC cluster |
| source_ids | Linked official reference IDs |
| website_record_url | Canonical page and record fragment |
| last_source_checked | Source-supplied date for 93 entries. For eight entries, the date of the evidence review described in metadata/source-review/records.json. This date can reflect archived material or official excerpts. |
| record_publication_date | LDC publication date or null |
| record_version | Source record version or null |
| dataset_version | Source index version, 4.0.0 |
| rights_status | index-metadata-only |
| legal_review_status | unconfirmed-for-release |
| information_status | index-only |
| source_id | Original reference identifier |
| source_url | Attribution link to the original source |
| related_record_ids | Sorted reverse links to records |

## Authentication references

In research/authentication.json, historical_reference points to the original source ID. Related_record_ids joins the reference to the indexed topics. Authority, title, url, locator and sha256 identify the official document and the relevant passage. Checked_on is the observation day. Scope and exclusions limit the use of this evidence. Legal_review_status records completion of the release review. Rights_status identifies CC BY 4.0 for original IGA material only. See RIGHTS.md for exclusions. The two references are supplementary and do not change the original source register.

## Provision map and synthetic evidence checks

In research/provenance.json, record_id identifies a finding or route. Index_id joins to the underlying LDC item. Citation_key joins the record ID to the release version. Source_id, source_type, url and sha256 identify the primary document. Locator identifies the provision. Source_checked_on is the date of the repeat fingerprint check.

In research/decision-cases.json, procedure is standard, historical or exception. Reference is property, transaction, missing or unknown. Sequence is before, after or unknown relative to DAB issuance. Currency is foreign or TRY. Submission is before, after or unknown relative to recording the undertaking. The two synthetic property pairs and the declared and paid totals are whole USD strings. Expected_status is checks-met, issue or manual-review. The script emits check results and supporting evidence IDs. No outcome represents legal eligibility.
