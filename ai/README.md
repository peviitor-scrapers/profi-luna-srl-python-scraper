# Note pentru mentenanță (AI)

## Identitate

- Firmă: **PROFI LUNA S.R.L.**, CIF `43842746`, brand de site **Luna Cleaning**.
- Sursă: API-ul public ANOFM `vw_public_job_posting`, filtrat după
  `employer_tax_code = 43842746`.
- 9to5.ro oglindește aceleași oferte ANOFM; nu este sursă separată.

## Fișiere

| Fișier | Rol |
| --- | --- |
| `scraper/config/company.json` | identitatea firmei (sursa unică de adevăr) |
| `scraper/config/scraper.json` | sursa, prefixul URL, limita de 180 de zile |
| `scraper/anaf.py` | citirea ofertelor ANOFM |
| `scraper/api.py` | upload, ștergere, citire joburi și companie |
| `scraper/index.py` | orchestrare + regenerarea `docs/` |
| `scraper/validate_jobs.py` | verificare/ștergere joburi expirate |
| `scraper/recover.py` | refacerea companiei în company core |

## Comenzi utile

```bash
python -m unittest discover -s tests -v
python -m scraper.index --upload
python -m scraper.validate_jobs --mode content --dry-run
python -m scraper.recover --dry-run
curl -s "https://api.peviitor.ro/v1/scraper/jobs/?cif=43842746&rows=500"
```

## Reguli

- Nu șterge joburi din afara prefixului
  `https://mediere.anofm.ro/app/module/mediere/job/`.
- Dacă ANOFM este indisponibil, scraperul iese cu eroare și **nu** atinge
  joburile existente.
- Nu include nume de persoane, telefoane personale sau date din CV-uri.
