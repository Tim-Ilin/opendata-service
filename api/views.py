import re
from django.core.cache import cache
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from core.models import PhoneRange

def normalize_phone_number(phone):
    # Убираем все нечисловые символы
    digits = re.sub(r'\D', '', phone)
    
    # Нормализуем номер
    if len(digits) == 10:
        return '7' + digits
    elif len(digits) == 11 and (digits.startswith('7') or digits.startswith('8')):
        return '7' + digits[1:]  # Всегда используем код России '7'
    return None

class PhoneLookupAPI(APIView):
    def get(self, request, phone):
        normalized_phone = normalize_phone_number(phone)
        if not normalized_phone:
            return Response(
                {"error": "Invalid phone format"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        def_code = normalized_phone[1:4]
        suffix = normalized_phone[4:]
        
        try:
            # Проверяем кэш
            cache_key = f"phone_lookup_{normalized_phone}"
            cached_result = cache.get(cache_key)
            if cached_result:
                return Response(cached_result)
            
            # Ищем в базе данных
            record = PhoneRange.objects.get(
                def_code=def_code,
                start_range__lte=suffix,
                end_range__gte=suffix
            )
            
            result = {
                "phone": normalized_phone,
                "operator": record.operator,
                "region": record.region,
                "territory": record.territory,
                "inn": record.inn,
                "def_code": record.def_code,
                "range": f"{record.start_range}-{record.end_range}",
                "last_updated": record.last_updated.isoformat(),
            }
            
            # Сохраняем в кэше на 24 часа
            cache.set(cache_key, result, 86400)
            return Response(result)
            
        except PhoneRange.DoesNotExist:
            return Response(
                {"error": "Phone range not found"},
                status=status.HTTP_404_NOT_FOUND
            )

class SystemStatusAPI(APIView):
    def get(self, request):
        return Response({
            "last_updated": cache.get('data_last_updated'),
            "total_records": PhoneRange.objects.count(),
            "next_update_hour": cache.get('UPDATE_HOUR', 3),
            "next_update_minute": cache.get('UPDATE_MINUTE', 0),
        })
