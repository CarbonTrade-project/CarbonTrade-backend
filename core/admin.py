from django.contrib import admin

# Register your models here.
from .models import Item, TradeRecord  # 匯入新的 TradeRecord

admin.site.register(Item)
admin.site.register(TradeRecord)         # 註冊到後台