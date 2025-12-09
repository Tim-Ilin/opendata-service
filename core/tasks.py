from celery import shared_task
from django.core.management import call_command
from django.core.cache import cache
from django.utils import timezone

@shared_task
def update_phone_ranges_task():
    try:
        result = call_command('update_phone_ranges')
        success = "success" in result.lower()
        
        if success:
            cache.set('data_last_updated', timezone.now(), timeout=None)
            return {"status": "success", "message": "Data updated successfully"}
    except Exception as e:
        return {"status": "error", "message": str(e)}
