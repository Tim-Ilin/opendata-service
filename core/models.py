from django.db import models

class PhoneRange(models.Model):
    def_code = models.CharField("Код DEF", max_length=3)
    start_range = models.CharField("Начало диапазона", max_length=7)
    end_range = models.CharField("Конец диапазона", max_length=7)
    operator = models.CharField("Оператор", max_length=255)
    region = models.CharField("Регион", max_length=100)
    territory = models.CharField("Территория ГАР", max_length=100)
    inn = models.CharField("ИНН", max_length=15)
    last_updated = models.DateField("Дата обновления", auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['def_code', 'start_range', 'end_range']),
            models.Index(fields=['last_updated']),
        ]

    def __str__(self):
        return f"{self.def_code}: {self.start_range}-{self.end_range}"
