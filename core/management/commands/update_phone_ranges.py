import csv
import re

import requests
from io import StringIO
from django.core.management.base import BaseCommand
from django.core.cache import cache
from core.models import PhoneRange
from bs4 import BeautifulSoup

USER_AGENT_HEADER = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0"}

class Command(BaseCommand):
    help = "Обновление базы диапазонов номеров"

    def handle(self, *args, **options):
        total_count = 0

        # Удаляем старые данные
        PhoneRange.objects.all().delete()

        # Get current CSV download URLs from portal
        try:
            main_page = requests.get('https://opendata.digital.gov.ru/registry/numeric/downloads/', headers=USER_AGENT_HEADER)
            main_page.raise_for_status()
            soup = BeautifulSoup(main_page.text, 'html.parser')
            csv_urls = [a["href"] for a in soup.select('div.flex.mt-4 a[href]')]

            # Verify we got the 4 expected files
            if len(csv_urls) != 4:
                raise ValueError(f"Expected 4 CSV files but found {len(csv_urls)}")
        except Exception as e:
            self.stderr.write(f"Failed to get CSV URLs: {str(e)}")
            return

        for url in csv_urls:
            self.stdout.write(f"Processing {url}")
            response = requests.get(url, verify=True, headers=USER_AGENT_HEADER)
            response.encoding = 'utf-8-sig'
            content = response.text

            reader = csv.DictReader(
                StringIO(content),
                delimiter=';',
                fieldnames=[
                    'def_code', 'start_range', 'end_range', 'capacity',
                    'operator', 'region', 'territory', 'inn'
                ]
            )

            # Пропускаем заголовок
            next(reader, None)

            batch = []
            for row in reader:
                if not row['def_code']:
                    continue

                batch.append(PhoneRange(
                    def_code=row['def_code'].strip(),
                    start_range=row['start_range'].zfill(7),
                    end_range=row['end_range'].zfill(7),
                    operator=row['operator'].strip(),
                    region=row['region'].strip(),
                    territory=row['territory'].strip(),
                    inn=row['inn'].strip(),
                ))
                if len(batch) >= 1000:
                    PhoneRange.objects.bulk_create(batch)
                    total_count += len(batch)
                    batch = []

            if batch:
                PhoneRange.objects.bulk_create(batch)
                total_count += len(batch)

        # Очищаем кэш и устанавливаем время обновления
        cache.clear()
        self.stdout.write(self.style.SUCCESS(f"Обновлено {total_count} записей"))
