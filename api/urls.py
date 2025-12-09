from django.urls import path
from .views import PhoneLookupAPI, SystemStatusAPI

urlpatterns = [
    path('lookup/<str:phone>', PhoneLookupAPI.as_view(), name='phone_lookup'),
    path('status/', SystemStatusAPI.as_view(), name='system_status'),
]
