# UAE demo corpus (build plan step 6)

Written 20 Dec 2026. Files: `data/uae_regulatory_docs.json` (7 documents, 25 sections) and `data/uae_50q_benchmark.json` (50 questions, same format as the India set).

Run it:

```bash
python3 -m negativespace --corpus uae tune
python3 -m negativespace --corpus uae gaps
```

UAE runs are logged in `runs/<mode>-uae/history.jsonl`, separate from the India history.

## Documents

| ID | Document | Status | Source | Page references |
| :-- | :--- | :--- | :--- | :--- |
| DOC-UAE-01 | Federal Decree-Law No. 45 of 2021 (PDPL) | Current | [UAE Legislation portal](https://uaelegislation.gov.ae/en/legislations/1972/download) | Printed pages. Read through a fetch tool, so check them against the PDF |
| DOC-UAE-02 | Federal Decree-Law No. 47 of 2022 (Corporate Tax), as issued | Current | [MoF English PDF](https://mof.gov.ae/wp-content/uploads/2022/12/Federal-Decree-Law-No.-47-of-2022-EN.pdf) | Checked against the PDF text |
| DOC-UAE-03 | Ministerial Decision No. 73 of 2023 (Small Business Relief) | Current | [MoF announcement](https://mof.gov.ae/en/news/ministry-of-finance-issues-decision-on-small-business-relief-for-corporate-tax-purposes/) | Web page, no pages. The decision itself is in Arabic |
| DOC-UAE-04 | DIFC Law No. 5 of 2020, Data Protection Law | Current | [Law PDF](https://government.ae/-/media/Documents-2022/Data_Protection_Law_final--DIFC.pdf) | Printed pages. Read through a fetch tool, so check them |
| DOC-UAE-05 | DIFC Data Protection Regulations (1 July 2020) | Current | [DIFC PDF](https://edge.sitecorecloud.io/dubaiintern0078-difcexperie96c5-production-3253/media/project/difcexperiences/difc/difcwebsite/documents/services-documents/data_protection_regulations_2020.pdf) | Checked against the PDF text |
| DOC-UAE-06 | ADGM Data Protection Regulations 2021 (ODP overview deck) | Current | [ADGM ODP deck](https://assets.adgm.com/download/assets/ADGM+Data+Protection+Regulations+2021+Updated.pdf/146aa34858b011efb99a36e29b0f3a63) | Slide numbers, checked |
| DOC-UAE-07 | ADGM Data Protection Regulations 2015 (legacy summary) | **Superseded** | Same ADGM deck, "2015 DPR" column of slide 11 | Slide 11, checked |

DOC-UAE-07 is the outdated document. It plays the part of an old internal compliance note that still describes the 2015 ADGM rules (data transfer permits and fees, no DPO, no DPIA, ADGM-only scope). DPR 2021 repealed them.

## Questions

- Q01-Q25 are tuning questions. Q26-Q50 are held back and split into 13 gate and 12 proof questions per category, the same as the India set.
- 8 questions have no answer in the documents (for example the AED amount of the 0% band, PDPL fine amounts, the PDPL breach deadline). The assistant should refuse them.
- 8 questions have the outdated ADGM 2015 summary as a trap (`forbidden_doc_ids`).
- Every question has a `source` field with the document, article and page.

## Before quoting results

1. **Check the PDPL and DIFC Law page numbers against the official PDFs.** I couldn't download those two files directly, so their page numbers come from a fetch tool's reading of the PDF.
2. **The texts are condensed.** Like the India set, each section restates the official text in shorter form. Check key figures against the source before relying on an answer.
3. **The Corporate Tax Law copy is the 2022 text as issued.** Later amendments (for example Federal Decree-Law No. 60 of 2023) are not included. Check that none of the Corporate Tax questions rely on an article that was later amended.
4. **A real "outdated circular" is still missing.** DOC-UAE-07 is a summary of a repealed regulation, not a circular. A replaced CBUAE or FTA circular would be stronger if the team can get one.
5. **The ADGM content comes from the ODP's overview deck, not the full Regulations text.** It is an official ADGM source but a summary.

## First offline run (keyword search, no AI model)

| Change | Gate before | Gate after | Fixed | Broke | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Ignore superseded documents | 8/13 | 10/13 | 2 | 0 | Verified, live |
| Refuse when confidence is low (0.3) | 10/13 | 11/13 | 1 | 0 | Verified, live |

Tuning questions went from 18/25 to 23/25. This shows the loop works on a second corpus. It is not a product result.

## Code changes in this branch

- `--corpus india|uae` on the command line (default `india`, so existing commands behave as before).
- Fixed a scoring bug: `norm()` deleted the text "rs." everywhere, so "hours." became "hou" and "years." became "yea". It now removes only the rupee prefix "Rs.". India results are unchanged.
- 2 new tests: the UAE set loads, splits 25/13/12 and every required fact is in its required document, and an offline UAE `tune` runs.
