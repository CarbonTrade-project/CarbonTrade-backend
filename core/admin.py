from django.contrib import admin
from .models import (
    CarbonTradingRecord,
    Detection,
    Employee,
    Error,
    Exchange,
    Factory,
    Handling,
    Log,
    Sensor,
    SensorData,
)

# 將全部 10 張資料表註冊到 Django 管理後台
admin.site.register(Factory)
admin.site.register(Sensor)
admin.site.register(Employee)
admin.site.register(SensorData)
admin.site.register(Log)
admin.site.register(Error)
admin.site.register(Detection)
admin.site.register(Handling)
admin.site.register(Exchange)
admin.site.register(CarbonTradingRecord)