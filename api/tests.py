from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from core.models import PhoneRange

class PhoneLookupAPITests(APITestCase):
    def setUp(self):
        self.url = reverse('phone_lookup', kwargs={'phone': '7912345678'})
        PhoneRange.objects.create(
            def_code='912',
            start_range='3450000',
            end_range='3459999',
            operator='Тестовый оператор',
            region='Тестовый регион',
            territory='Тестовая территория',
            inn='1234567890'
        )

    def test_valid_phone_lookup(self):
        response = self.client.get(reverse('phone_lookup', kwargs={'phone': '79123456789'}))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['operator'], 'Тестовый оператор')
    
    def test_phone_not_found(self):
        response = self.client.get(reverse('phone_lookup', kwargs={'phone': '79001112233'}))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    
    def test_invalid_phone_format(self):
        response = self.client.get(reverse('phone_lookup', kwargs={'phone': 'invalid'}))
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

class SystemStatusAPITests(APITestCase):
    def setUp(self):
        self.url = reverse('system_status')
        PhoneRange.objects.create(
            def_code='912',
            start_range='3450000',
            end_range='3459999',
            operator='Оператор',
            region='Регион'
        )

    def test_system_status(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('total_records', response.data)
        self.assertEqual(response.data['total_records'], 1)
