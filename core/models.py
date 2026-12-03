from django.db import models

# Create your models here.

class Item(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'items'  # 指定在 Neon PostgreSQL 中的實際資料表名稱

    def __str__(self):
        return self.name


class TradeRecord(models.Model):
    buyer = models.CharField(max_length=100)          # 買方名稱 (文字)
    seller = models.CharField(max_length=100)         # 賣方名稱 (文字)
    amount = models.IntegerField()                    # 交易碳權噸數 (整數)
    price_per_ton = models.DecimalField(max_digits=10, decimal_places=2)  # 每噸單價 (小數)
    traded_at = models.DateTimeField(auto_now_add=True) # 交易時間 (自動填入)

    class Meta:
        db_table = 'trade_records'  # 在 NeonDB 顯示的實際資料表名稱

    def __str__(self):
        return f"{self.buyer} 購買 {self.amount} 噸"