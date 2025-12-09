from django.test import TestCase
from django.core.management import call_command
from django.core.cache import cache
from core.models import PhoneRange
from unittest.mock import patch, MagicMock
from io import StringIO
import requests

class PhoneRangeModelTest(TestCase):
    def test_create_phone_range(self):
        pr = PhoneRange.objects.create(
            def_code='912',
            start_range='0000000',
            end_range='9999999',
            operator='Тест',
            region='Регион'
        )
        self.assertEqual(str(pr), "912: 0000000-9999999")

class UpdatePhoneRangesCommandTest(TestCase):
    @patch('requests.get')
    def test_successful_update(self, mock_get):
        # Mock HTML page with CSV links
        mock_html = """
        <html>
            <body>
                <div class="flex mt-4">
                    <a href="http://test.com/file1.csv">File 1</a>
                    <a href="http://test.com/file2.csv">File 2</a>
                    <a href="http://test.com/file3.csv">File 3</a>
                    <a href="http://test.com/file4.csv">File 4</a>
                </div>
            </body>
        </html>
        """

        # Mock CSV content
        csv_content = """АВС/Код DEF;От;До;Емкость;Оператор;Регион;Территория ГАР;ИНН
912;1234567;7654321;1000000;"Test Operator";"Test Region";"Test Territory";1234567890
913;1111111;2222222;1000000;"Another Operator";"Another Region";"Another Territory";9876543210"""

        # Configure mock responses
        mock_responses = [
            MagicMock(text=mock_html, status_code=200),
            MagicMock(text=csv_content, status_code=200, encoding='utf-8-sig'),
            MagicMock(text="", status_code=200, encoding='utf-8-sig'),
            MagicMock(text="", status_code=200, encoding='utf-8-sig'),
            MagicMock(text="", status_code=200, encoding='utf-8-sig'),
        ]

        mock_get.side_effect = mock_responses

        # Set initial cache value
        cache.set('test_key', 'test_value')

        # Run command
        out = StringIO()
        call_command('update_phone_ranges', stdout=out)
        output = out.getvalue()

        # Verify
        self.assertIn('Processing http://test.com/file1.csv', output)
        self.assertIn('Обновлено 2 записей', output)
        self.assertEqual(PhoneRange.objects.count(), 2)
        self.assertIsNone(cache.get('test_key'))  # Cache should be cleared

        # Verify data
        pr1 = PhoneRange.objects.get(def_code='912')
        self.assertEqual(pr1.start_range, '1234567')
        self.assertEqual(pr1.operator, 'Test Operator')

    @patch('requests.get')
    def test_failed_html_fetch(self, mock_get):
        mock_get.return_value = MagicMock(
            status_code=404,
            text="Not Found",
            raise_for_status=MagicMock(side_effect=requests.HTTPError("404 Not Found"))
        )

        out = StringIO()
        err = StringIO()
        call_command('update_phone_ranges', stdout=out, stderr=err)

        self.assertIn('Failed to get CSV URLs', err.getvalue())
        self.assertEqual(PhoneRange.objects.count(), 0)

    @patch('requests.get')
    def test_wrong_number_of_csv_files(self, mock_get):
        # Mock HTML with only 3 CSV files
        mock_html = """
        <html>
            <body>
                <div class="flex mt-4">
                    <a href="http://test.com/file1.csv">File 1</a>
                    <a href="http://test.com/file2.csv">File 2</a>
                    <a href="http://test.com/file3.csv">File 3</a>
                </div>
            </body>
        </html>
        """

        mock_get.return_value = MagicMock(text=mock_html, status_code=200)

        out = StringIO()
        err = StringIO()
        call_command('update_phone_ranges', stdout=out, stderr=err)

        self.assertIn('Expected 4 CSV files but found 3', err.getvalue())
        self.assertEqual(PhoneRange.objects.count(), 0)

    @patch('requests.get')
    def test_empty_csv_files(self, mock_get):
        # Mock HTML with 4 CSV files
        mock_html = """
        <html>
            <body>
                <div class="flex mt-4">
                    <a href="http://test.com/file1.csv">File 1</a>
                    <a href="http://test.com/file2.csv">File 2</a>
                    <a href="http://test.com/file3.csv">File 3</a>
                    <a href="http://test.com/file4.csv">File 4</a>
                </div>
            </body>
        </html>
        """

        # Mock empty CSV content
        csv_content = """АВС/Код DEF;От;До;Емкость;Оператор;Регион;Территория ГАР;ИНН"""

        mock_responses = [
            MagicMock(text=mock_html, status_code=200),
            MagicMock(text=csv_content, status_code=200, encoding='utf-8-sig'),
            MagicMock(text=csv_content, status_code=200, encoding='utf-8-sig'),
            MagicMock(text=csv_content, status_code=200, encoding='utf-8-sig'),
            MagicMock(text=csv_content, status_code=200, encoding='utf-8-sig'),
        ]

        mock_get.side_effect = mock_responses

        # Run command
        out = StringIO()
        call_command('update_phone_ranges', stdout=out)
        output = out.getvalue()

        # Verify
        self.assertIn('Обновлено 0 записей', output)
        self.assertEqual(PhoneRange.objects.count(), 0)

    @patch('requests.get')
    def test_csv_with_missing_def_code(self, mock_get):
        # Mock HTML with 4 CSV files
        mock_html = """
        <html>
            <body>
                <div class="flex mt-4">
                    <a href="http://test.com/file1.csv">File 1</a>
                    <a href="http://test.com/file2.csv">File 2</a>
                    <a href="http://test.com/file3.csv">File 3</a>
                    <a href="http://test.com/file4.csv">File 4</a>
                </div>
            </body>
        </html>
        """

        # Mock CSV content with missing def_code
        csv_content = """АВС/Код DEF;От;До;Емкость;Оператор;Регион;Территория ГАР;ИНН
;1234567;7654321;1000000;"Test Operator";"Test Region";"Test Territory";1234567890
913;1111111;2222222;1000000;"Another Operator";"Another Region";"Another Territory";9876543210"""

        mock_responses = [
            MagicMock(text=mock_html, status_code=200),
            MagicMock(text=csv_content, status_code=200, encoding='utf-8-sig'),
            MagicMock(text="", status_code=200, encoding='utf-8-sig'),
            MagicMock(text="", status_code=200, encoding='utf-8-sig'),
            MagicMock(text="", status_code=200, encoding='utf-8-sig'),
        ]

        mock_get.side_effect = mock_responses

        # Run command
        out = StringIO()
        call_command('update_phone_ranges', stdout=out)
        output = out.getvalue()

        # Verify only valid record was added
        self.assertIn('Обновлено 1 записей', output)
        self.assertEqual(PhoneRange.objects.count(), 1)
        self.assertEqual(PhoneRange.objects.first().def_code, '913')

    @patch('requests.get')
    def test_csv_with_whitespace_handling(self, mock_get):
        # Mock HTML with 4 CSV files
        mock_html = """
        <html>
            <body>
                <div class="flex mt-4">
                    <a href="http://test.com/file1.csv">File 1</a>
                    <a href="http://test.com/file2.csv">File 2</a>
                    <a href="http://test.com/file3.csv">File 3</a>
                    <a href="http://test.com/file4.csv">File 4</a>
                </div>
            </body>
        </html>
        """

        # Mock CSV content with extra whitespace and valid 7-digit ranges
        csv_content = """АВС/Код DEF;От;До;Емкость;Оператор;Регион;Территория ГАР;ИНН
912;1234567;7654321;1000000;"Test Operator";"Test Region";"Test Territory";1234567890"""

        mock_responses = [
            MagicMock(text=mock_html, status_code=200),
            MagicMock(text=csv_content, status_code=200, encoding='utf-8-sig'),
            MagicMock(text="", status_code=200, encoding='utf-8-sig'),
            MagicMock(text="", status_code=200, encoding='utf-8-sig'),
            MagicMock(text="", status_code=200, encoding='utf-8-sig'),
        ]

        mock_get.side_effect = mock_responses

        # Run command
        out = StringIO()
        call_command('update_phone_ranges', stdout=out)
        output = out.getvalue()

        # Verify whitespace was handled correctly
        self.assertIn('Обновлено 1 записей', output)
        self.assertEqual(PhoneRange.objects.count(), 1)
        pr = PhoneRange.objects.first()
        self.assertEqual(pr.start_range, '1234567')
        self.assertEqual(pr.end_range, '7654321')
        self.assertEqual(pr.operator, 'Test Operator')
        self.assertEqual(pr.inn, '1234567890')
