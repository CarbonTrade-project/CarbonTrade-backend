import secrets
from django.db import models, connection
from django.contrib.auth.models import AbstractUser

# 廠房
class Factory(models.Model):
    factory_index = models.CharField(max_length=10, unique=True, verbose_name='工廠編號', primary_key=True)
    name = models.CharField(max_length=50, verbose_name='工廠名稱')
    address = models.CharField(max_length=255, verbose_name='地址')
    purpose = models.CharField(max_length=100, verbose_name='用途')
    remaining_carbon_quota = models.DecimalField(max_digits=12, decimal_places=2, verbose_name='剩餘碳額度')

    class Meta:
        db_table = 'factorys'
    
    def __str__(self):
        return f'{self.factory_index} - {self.name}'


# 感測器
class Sensor(models.Model):
    sensor_index = models.CharField(max_length=10, unique=True, verbose_name='感測器編號', primary_key=True)
    brand_model = models.CharField(max_length=50, verbose_name='廠牌型號')
    data_range = models.TextField(blank=True, verbose_name='資料範圍')
    remark = models.TextField(blank=True, verbose_name='備註')
    
    factory = models.ForeignKey(
        Factory,
        to_field='factory_index',
        db_column='factory_index',
        on_delete=models.CASCADE,
        related_name='sensors',
        verbose_name='建築編號',
    )

    class Meta:
        db_table = 'sensors'

    def __str__(self):
        return f'{self.sensor_index} ({self.brand_model})'


# 員工
class Employee(models.Model):
    employee_index = models.CharField(max_length=10, unique=True, verbose_name='員工編號', primary_key=True)
    name = models.CharField(max_length=100, verbose_name='姓名')
    title = models.CharField(max_length=20, verbose_name='職稱')
    phone = models.CharField(max_length=10, verbose_name='電話')
    
    factory = models.ForeignKey(
        Factory,
        to_field='factory_index',
        db_column='factory_index',
        on_delete=models.CASCADE,
        related_name='employees',
        verbose_name='建築編號',
    )

    # 對應的登入帳號（用 username 連結）。舊資料沒有帳號，所以可以是空值
    # 帳號被刪除時，員工資料保留，這一欄改成空值
    user = models.ForeignKey(
        'User',
        to_field='username',
        db_column='username',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='employee_records',
        verbose_name='帳號',
    )
    
    class Meta:
        db_table = 'employees'
    
    def __str__(self):
        return f'{self.employee_index} - {self.name}'


# 感測器資料
class SensorData(models.Model):
    data_index = models.CharField(max_length=10, unique=True, verbose_name='資料編號', primary_key=True)
    timestamp = models.DateTimeField(verbose_name='時間戳')
    data_type = models.CharField(max_length=100, verbose_name='資料型態')
    value = models.DecimalField(max_digits=14, decimal_places=4, verbose_name='數值')
    
    sensor = models.ForeignKey(
        Sensor,
        to_field='sensor_index',
        db_column='sensor_index',
        on_delete=models.CASCADE,
        related_name='sensor_datas',
        verbose_name='感測器編號',
    )
    
    class Meta:
        db_table = 'sensor_datas'
        
    def __str__(self):
        return f'{self.data_index} ({self.data_type}: {self.value})'


# 日誌
class Log(models.Model):
    log_index = models.CharField(max_length=10, unique=True, verbose_name='日誌編號', primary_key=True)
    timestamp = models.DateTimeField(verbose_name='時間戳')
    content = models.TextField(verbose_name='日誌內容')
    
    sensor = models.ForeignKey(
        Sensor,
        to_field='sensor_index',
        db_column='sensor_index',
        on_delete=models.CASCADE,
        related_name='logs',
        verbose_name='感測器編號',
    )
    
    class Meta:
        db_table = 'logs'
        
    def __str__(self):
        return f'{self.log_index} ({self.timestamp})'


# 異常
class Error(models.Model):
    error_index = models.CharField(max_length=10, unique=True, verbose_name='異常編號', primary_key=True)
    error_type = models.CharField(max_length=50, verbose_name='異常類型')
    description = models.TextField(verbose_name='異常描述')
    event = models.TextField(verbose_name='事件')
    is_handled = models.BooleanField(default=False, verbose_name='處理情況')
    handler_employee_ids = models.CharField(
        max_length=10,
        null=True,
        blank=True,
        default=None,
        verbose_name='處理員工編號',
    )
    
    class Meta:
        db_table = 'errors'
        
    def __str__(self):
        return f'{self.error_index} - {self.error_type}'


# 發現
class Detection(models.Model):
    log = models.ForeignKey(
        Log,
        to_field='log_index',
        db_column='log_index',
        on_delete=models.CASCADE,
        related_name='detections',
        verbose_name='日誌編號',
    )
    error = models.ForeignKey(
        Error,
        to_field='error_index',
        db_column='error_index',
        on_delete=models.CASCADE,
        related_name='detections',
        verbose_name='異常編號',
    )
    
    class Meta:
        db_table = 'detection'
        unique_together = ('log', 'error')  # 複合唯一鍵
    
    def __str__(self):
        return f'{self.log_id} -> {self.error_id}'


# 處理
class Handling(models.Model):
    error = models.ForeignKey(
        Error,
        to_field='error_index',
        db_column='error_index',
        on_delete=models.CASCADE,
        related_name='handlings',
        verbose_name='異常編號',
    )
    
    employee = models.ForeignKey(
        Employee,
        to_field='employee_index',
        db_column='employee_index',
        on_delete=models.CASCADE,
        related_name='handlings',
        verbose_name='員工編號',
    )
    
    class Meta:
        db_table = 'handling'
        unique_together = ('error', 'employee')  # 複合唯一鍵
    
    def __str__(self):
        return f'{self.error_id} 由 {self.employee_id} 處理'


# 9. 交易所 (4筆)
class Exchange(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name='交易所名稱', primary_key=True)
    country = models.CharField(max_length=50, verbose_name='交易所國家')
    currency = models.CharField(max_length=10, verbose_name='貨幣單位')
    
    class Meta:
        db_table = 'exchanges'
        
    def __str__(self):
        return f'{self.name} ({self.currency})'


# 10. 碳交易紀錄 (96筆)
class CarbonTradingRecord(models.Model):
    record_index = models.CharField(max_length=10, unique=True, verbose_name='交易紀錄表編號', primary_key=True)
    traded_at = models.DateTimeField(verbose_name='交易時間')
    amount = models.IntegerField(verbose_name='交易數量')
    unit_price = models.DecimalField(max_digits=12, decimal_places=2, verbose_name='交易單價')
    is_paid = models.BooleanField(default=False, verbose_name='是否收款')
    
    exchange = models.ForeignKey(
        Exchange,
        to_field='name',
        db_column='exchange_name',
        on_delete=models.CASCADE,
        related_name='trading_records',
        verbose_name='交易所',
    )
    
    factory = models.ForeignKey(
        Factory,
        to_field='factory_index',
        db_column='factory_index',
        on_delete=models.CASCADE,
        related_name='trading_records',
        verbose_name='建築編號',
    )
    
    class Meta:
        db_table = 'carbon_trading_records'
    
    def __str__(self):
        return f'{self.record_index} ({self.factory_id} - {self.amount}噸)'
    

class User(AbstractUser):
    ROLE_CHOICES = [
        ("owner", "Factory Owner"),
        ("employee", "Employee"),
    ]

    display_name = models.CharField(max_length=100, blank=True, default="", verbose_name="顯示名稱")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="employee", verbose_name="角色")
    owned_factories = models.ManyToManyField(
        "Factory", blank=True, related_name="owners", verbose_name="擁有的工廠"
    )
    assigned_factories = models.ManyToManyField(
        "Factory", blank=True, related_name="assigned_users", verbose_name="指派的工廠"
    )
    job_title = models.CharField(max_length=100, blank=True, default="", verbose_name="職稱")
    telephone = models.CharField(max_length=30, blank=True, default="", verbose_name="電話")

    class Meta:
        db_table = "users"

# 上傳需要用的API key/token
class FactoryApiKey(models.Model):
    uid = models.CharField(
        max_length=10,
        primary_key=True,
        editable=False,
        verbose_name="API Key UID",
    )
    factory = models.ForeignKey(
        Factory,
        to_field="factory_index",
        db_column="factory_index",
        on_delete=models.CASCADE,
        related_name="api_keys",
        verbose_name="工廠編號",
    )
    name = models.CharField(
        max_length=100,
        blank=True,
        default="api-key",
        verbose_name="API Key 名稱",
    )
    api_key = models.CharField(
        max_length=64,
        unique=True,
        db_index=True,
        verbose_name="API Key",
    )
    is_active = models.BooleanField(default=True, verbose_name="是否啟用")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="建立時間")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="最後更新時間")
    last_used_at = models.DateTimeField(null=True, blank=True, verbose_name="最後上傳時間")

    class Meta:
        db_table = "factory_api_keys"

    @staticmethod
    def generate_key():
        return f"fk_{secrets.token_urlsafe(32)}"

    @staticmethod
    def generate_uid():
        """使用 PostgreSQL Sequence 產生防併發衝突的 A000000001 格式 UID"""
        with connection.cursor() as cursor:
            cursor.execute("CREATE SEQUENCE IF NOT EXISTS factory_api_key_uid_seq START 1;")
            cursor.execute("SELECT nextval('factory_api_key_uid_seq');")
            next_num = cursor.fetchone()[0]
        return f"A{next_num:09d}"

    def save(self, *args, **kwargs):
        if not self.uid:
            self.uid = self.generate_uid()
        super().save(*args, **kwargs)