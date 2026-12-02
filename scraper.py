#!/usr/bin/env python3
"""Scraper pentru PROFI LUNA S.R.L. (CIF 43842746) - peviitor.ro.

Sursa: API-ul public al portalului ANOFM (mediere.anofm.ro), filtrat după
employer_tax_code = CIF. Sunt excluse anunțurile expirate (job_expiry_date)
și cele mai vechi de 180 de zile.

Repo dedicat deoarece runnerul central ANOFM nu livrează joburile acestei firme
(GET /v1/scraper/jobs/?cif=43842746 -> 404 la data verificării, 30.11.2026).
9to5.ro oglindește aceleași oferte din ANOFM, deci nu e sursă separată.

După fiecare rulare cu --upload, joburile publicate anterior din aceeași sursă
care nu mai apar în listarea curentă sunt șterse prin
DELETE /v1/scraper/jobs/delete/. Astfel un anunț expirat nu rămâne în peviitor.
"""

import argparse
import html as H
import json
import urllib.request
from datetime import date, datetime, timezone

import peviitor

CIF = "43842746"
COMPANY = "PROFI LUNA S.R.L."
LOCATION = "Cluj-Napoca"
SOURCE = "https://mediere.anofm.ro/api/entity/vw_public_job_posting"
API = SOURCE
LINK = "https://mediere.anofm.ro/app/module/mediere/job/{}"
UPLOAD_URL = "https://api.peviitor.ro/v1/scraper/jobs/upload/"
USER_AGENT = "profi-luna-srl-python-scraper"
PREFIXES = ("https://mediere.anofm.ro/app/module/mediere/job/",)
MAX_AGE = 180


def clean(text):
    return H.unescape(" ".join(str(text or "").split())).strip()


def find_jobs():
    jobs, page = [], 1
    seen = set()
    today = date.today().isoformat()
    while True:
        body = json.dumps({
            "current": page, "rowCount": 100,
            "sort": {"created_at": "desc"},
            "employer_tax_code": CIF,
        }).encode("utf-8")
        req = urllib.request.Request(
            API, data=body, method="POST",
            headers={"Content-Type": "application/json", "User-Agent": USER_AGENT},
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            payload = json.loads(resp.read().decode("utf-8", "replace"))
        rows = payload.get("rows") or []
        for row in rows:
            published = str(row.get("created_at") or "")[:10]
            if not published:
                continue
            try:
                age = (date.today() - date.fromisoformat(published)).days
            except ValueError:
                continue
            if age > MAX_AGE:
                continue
            valid_to = str(row.get("job_expiry_date") or "")[:10]
            if valid_to and valid_to < today:
                continue
            job_id = str(row.get("id") or "")
            title = clean(row.get("cor_name") or row.get("occupation"))
            if not job_id or not title or job_id in seen:
                continue
            seen.add(job_id)
            jobs.append({
                "title": title,
                "url": LINK.format(job_id),
                "date": published,
                "location": LOCATION,
            })
        if not rows or len(seen) >= int(payload.get("total") or 0):
            break
        page += 1
    return jobs


def build_job(job, scraped_at):
    return {
        "url": job["url"],
        "title": job["title"],
        "company": COMPANY,
        "cif": CIF,
        "location": [job.get("location") or LOCATION] if not isinstance(job.get("location"), list) else job["location"],
        "workmode": "on-site",
        "date": scraped_at,
        "status": "scraped",
    }


def upload(jobs):
    body = json.dumps(jobs, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        UPLOAD_URL, data=body, method="POST",
        headers={"Content-Type": "application/json", "User-Agent": USER_AGENT},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read().decode("utf-8", "replace")


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--upload", action="store_true")
    do_upload = parser.parse_args().upload
    scraped_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    print(f"Sursa: {SOURCE} (employer_tax_code={CIF})")
    jobs = find_jobs()
    print(f"Joburi gasite: {len(jobs)}")
    for job in jobs:
        print(f"  - {job['title']} | {job.get('date', '')} | {job['url']}")
    payload = [build_job(job, scraped_at) for job in jobs]
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    fresh = {job["url"] for job in jobs}
    if do_upload:
        if payload:
            print("Uploading...")
            print(upload(payload))
        else:
            print("No jobs found - nothing to upload.")
        deleted, failed = peviitor.cleanup_stale(
            CIF, fresh, PREFIXES, USER_AGENT, verify=True
        )
        print(f"Joburi expirate sterse: {len(deleted)}")
        for url in deleted:
            print(f"  - {url}")
        for url, error in failed:
            print(f"  ! {url}: {error}")
    else:
        stale, _ = peviitor.cleanup_stale(CIF, fresh, PREFIXES, USER_AGENT,
                                           dry_run=True, verify=True)
        print(f"DRY RUN - nothing was sent. Joburi expirate care ar fi sterse: {len(stale)}")
        for url in stale:
            print(f"  - {url}")


if __name__ == "__main__":
    main()
