import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import peviitor  # noqa: E402
import scraper  # noqa: E402


class TestScraper(unittest.TestCase):
    def test_constants(self):
        self.assertEqual(scraper.CIF, "43842746")
        self.assertTrue(scraper.COMPANY)
        self.assertEqual(scraper.LOCATION, "Cluj-Napoca")
        self.assertTrue(scraper.UPLOAD_URL.startswith("https://"))

    def test_build_job(self):
        job = scraper.build_job(
            {"title": "Test Job", "url": "https://example.com/job",
             "date": "2026-11-30", "location": ["Cluj-Napoca"]},
            "2026-11-30T12:00:00Z",
        )
        self.assertEqual(job["cif"], scraper.CIF)
        self.assertEqual(job["company"], scraper.COMPANY)
        self.assertEqual(job["title"], "Test Job")
        self.assertEqual(job["status"], "scraped")
        self.assertEqual(job["location"], ["Cluj-Napoca"])


class TestCleanup(unittest.TestCase):
    def test_stale_urls_only_for_our_source(self):
        existing = [
            {"url": "https://mediere.anofm.ro/app/module/mediere/job/1"},
            {"url": "https://www.9to5.ro/loc-de-munca/test/"},
        ]
        fresh = {"https://mediere.anofm.ro/app/module/mediere/job/2"}
        stale = peviitor.stale_urls(existing, fresh, scraper.PREFIXES)
        self.assertEqual(stale, ["https://mediere.anofm.ro/app/module/mediere/job/1"])

    def test_cleanup_deletes_only_stale_jobs_from_our_source(self):
        existing = [
            {"url": "https://mediere.anofm.ro/app/module/mediere/job/1"},
            {"url": "https://mediere.anofm.ro/app/module/mediere/job/2"},
            {"url": "https://www.9to5.ro/loc-de-munca/test/"},
        ]
        fresh = {"https://mediere.anofm.ro/app/module/mediere/job/2"}
        with mock.patch.object(peviitor, "existing_jobs", return_value=existing), \
                mock.patch.object(peviitor, "delete_job", return_value=True) as delete:
            deleted, failed = peviitor.cleanup_stale(
                scraper.CIF, fresh, scraper.PREFIXES
            )
        self.assertEqual(deleted, ["https://mediere.anofm.ro/app/module/mediere/job/1"])
        self.assertEqual(failed, [])
        delete.assert_called_once_with(
            "https://mediere.anofm.ro/app/module/mediere/job/1", "peviitor-scraper"
        )


if __name__ == "__main__":
    unittest.main()
