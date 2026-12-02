# profi-luna-srl-python-scraper

Scraper Python pentru joburile **PROFI LUNA S.R.L.** (CIF `43842746`), trimise către
[peviitor.ro](https://peviitor.ro). Brandul de site este **Luna Cleaning**.

Sursa: API-ul public [ANOFM](https://mediere.anofm.ro/) (`vw_public_job_posting`), filtrat după
`employer_tax_code = 43842746`. Anunțurile expirate (`job_expiry_date`) și cele mai vechi de
180 de zile sunt excluse. 9to5.ro oglindește aceleași oferte din ANOFM, deci nu e sursă separată.

Repo dedicat deoarece runnerul central nu livrează joburile acestei firme în API
(`/v1/scraper/jobs/?cif=43842746` -> 404 la data verificării, 30.11.2026).

La fiecare rulare cu `--upload`, joburile publicate anterior din aceeași sursă care
nu mai apar în listarea curentă (sau al căror URL răspunde 404/410) sunt șterse
prin `DELETE /v1/scraper/jobs/delete/`.

## Rulare

```bash
python scraper.py            # dry run
python scraper.py --upload   # trimite joburile către API
```

Workflow-ul `.github/workflows/scrape.yml` rulează zilnic și la `workflow_dispatch`.
