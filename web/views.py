import re
from django.shortcuts import render
from django.core.cache import cache
from core.models import PhoneRange

def normalize_phone(phone):
    digits = re.sub(r'\D', '', phone)
    if len(digits) == 11 and digits.startswith(('7', '8')):
        return '7' + digits[1:]  # Всегда используем 7 для международного формата
    elif len(digits) == 10:
        return '7' + digits
    return None

def index(request):
    context = {
        'next_update': f"{cache.get('UPDATE_HOUR', 3):02d}:{cache.get('UPDATE_MINUTE', 0):02d}"
    }
    
    if request.method == 'POST':
        phone = request.POST.get('phone', '')
        normalized = normalize_phone(phone)
        
        if normalized:
            def_code = normalized[1:4]
            suffix = normalized[4:]
            
            try:
                record = PhoneRange.objects.get(
                    def_code=def_code,
                    start_range__lte=suffix,
                    end_range__gte=suffix
                )
                context['result'] = record
                context['phone'] = normalized
            except PhoneRange.DoesNotExist:
                context['error'] = "Диапазон для этого номера не найден"
        else:
            context['error'] = "Неверный формат номера. Введите номер в формате 79998887766 или 89998887766"
    
    return render(request, 'web/index.html', context)
