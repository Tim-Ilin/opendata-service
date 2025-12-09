from django.test import TestCase, Client
from django.urls import reverse
from core.models import PhoneRange

class WebViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        PhoneRange.objects.create(
            def_code='912',
            start_range='3450000',
            end_range='3459999',
            operator='Тестовый оператор',
            region='Тестовый регион'
        )
    
    def test_valid_phone_submission(self):
        response = self.client.post(reverse('index'), {'phone': '79123456789'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Тестовый оператор')
    
    def test_invalid_phone_format(self):
        response = self.client.post(reverse('index'), {'phone': 'invalid'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Неверный формат номера')
    
    def test_phone_not_found(self):
        response = self.client.post(reverse('index'), {'phone': '79001112233'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Диапазон для этого номера не найден')
    
    def test_get_request(self):
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Проверка оператора связи')
