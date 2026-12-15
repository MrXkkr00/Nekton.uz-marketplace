import sys
from dataclasses import asdict

from django.core.management.base import BaseCommand

from importer.excel import run_import


class Command(BaseCommand):
    help = "Import catalog from Tavarlar.xlsx (uz) and Tavarlar_rus.xlsx (ru)"

    def add_arguments(self, parser):
        parser.add_argument("uz_file")
        parser.add_argument("ru_file")
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, uz_file, ru_file, dry_run, **opts):
        report = run_import(uz_file, ru_file, dry_run=dry_run)
        for k, v in asdict(report).items():
            if k != "errors":
                self.stdout.write(f"{k}={v}")
        self.stdout.write(f"errors={report.errors}")
        if not report.ok:
            sys.exit(1)
