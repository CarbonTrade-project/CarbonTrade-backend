import pandas as pd
from decimal import Decimal
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from core.models import (
    Factory,
    Sensor,
    Employee,
    SensorData,
    Log,
    Error,
    Detection,
    Handling,
    Exchange,
    CarbonTradingRecord,
)


def clean_str(val, max_len=None):
    """清理空值與數字型態轉字串的尾數 .0"""
    if pd.isna(val):
        return ""
    if isinstance(val, float) and val.is_integer():
        text = str(int(val))
    else:
        text = str(val).strip()
    return text[:max_len] if max_len else text


def parse_dt(val):
    """將時間字串轉為帶時區的 datetime"""
    dt = pd.to_datetime(val).to_pydatetime()
    if timezone.is_naive(dt):
        return timezone.make_aware(dt, timezone.get_current_timezone())
    return dt


class Command(BaseCommand):
    help = "將 Excel 檔案中的各個分頁資料個別或全部匯入資料庫"

    # 依照外鍵依賴排好順序的 10 個分頁
    ORDERED_SHEETS = [
        "工廠",
        "交易所",
        "異常",
        "感測器",
        "員工",
        "碳交易紀錄",
        "感測器資料",
        "日誌",
        "發現",
        "處理",
    ]

    def add_arguments(self, parser):
        parser.add_argument(
            "--file",
            type=str,
            default="C:/Users/yein8/Downloads/CarbonTrade_dataset1208.xlsx",
            help="Excel 檔案路徑（預設 CarbonTrade_dataset1208_2.xlsx）",
        )
        parser.add_argument(
            "--sheet",
            type=str,
            default="all",
            help="指定要上傳的單一分頁名稱（例如：工廠、感測器），預設為 all（全部依序上傳）",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        file_path = options["file"]
        target_sheet = options["sheet"]

        try:
            xls = pd.ExcelFile(file_path)
        except FileNotFoundError:
            raise CommandError(f"找不到 Excel 檔案：{file_path}")

        # 決定要匯入的分頁清單
        if target_sheet == "all":
            sheets_to_run = self.ORDERED_SHEETS
        else:
            if target_sheet not in self.ORDERED_SHEETS:
                raise CommandError(
                    f"不支援的分頁名稱「{target_sheet}」。可用分頁：{', '.join(self.ORDERED_SHEETS)}"
                )
            sheets_to_run = [target_sheet]

        for sheet in sheets_to_run:
            self.import_single_sheet(xls, sheet)

        self.stdout.write(self.style.SUCCESS("\n🎉 匯入作業完成！"))

    def import_single_sheet(self, xls, sheet_name):
        # 員工電話強制用str讀取
        if sheet_name == "員工":
            df = pd.read_excel(xls, sheet_name=sheet_name, dtype={"電話": str})
        else:
            df = pd.read_excel(xls, sheet_name=sheet_name)

        if sheet_name == "工廠":
            objs = [
                Factory(
                    factory_index=clean_str(r["工廠編號"], 10),
                    name=clean_str(r["工廠名稱"], 50),
                    address=clean_str(r["地址"], 255),
                    purpose=clean_str(r["用途"], 100),
                    remaining_carbon_quota=Decimal(str(r["剩餘碳額度"])),
                )
                for _, r in df.iterrows()
            ]
            Factory.objects.bulk_create(objs, ignore_conflicts=True)

        elif sheet_name == "交易所":
            objs = [
                Exchange(
                    name=clean_str(r["交易所名稱"], 100),
                    country=clean_str(r["交易所國家"], 50),
                    currency=clean_str(r["貨幣單位"], 10),
                )
                for _, r in df.iterrows()
            ]
            Exchange.objects.bulk_create(objs, ignore_conflicts=True)

        elif sheet_name == "異常":
            objs = [
                Error(
                    error_index=clean_str(r["異常編號"], 10),
                    error_type=clean_str(r["異常類型"], 50),
                    description=clean_str(r["異常描述"]),
                    event=clean_str(r["事件"]),
                    is_handled=bool(int(r["處理情況"])),
                )
                for _, r in df.iterrows()
            ]
            Error.objects.bulk_create(objs, ignore_conflicts=True)

        elif sheet_name == "感測器":
            objs = [
                Sensor(
                    sensor_index=clean_str(r["感測器編號"], 10),
                    brand_model=clean_str(r["廠牌型號"], 50),
                    data_range=clean_str(r["資料範圍"]),
                    remark=clean_str(r["備註"]),
                    factory_id=clean_str(r["建築編號"], 10),
                )
                for _, r in df.iterrows()
            ]
            Sensor.objects.bulk_create(objs, ignore_conflicts=True)

        elif sheet_name == "員工":
            objs = []
            for _, r in df.iterrows():
                phone = clean_str(r["電話"], 10)
                # 如果是 9 碼且開頭不是 0（例如 912345678），自動補回前面的 0
                if phone and len(phone) == 9 and not phone.startswith("0"):
                    phone = "0" + phone

                objs.append(
                    Employee(
                        employee_index=clean_str(r["員工編號"], 10),
                        name=clean_str(r["姓名"], 100),
                        title=clean_str(r["職稱"], 20),
                        phone=phone,
                        factory_id=clean_str(r["建築編號"], 10),
                    )
                )
            Employee.objects.bulk_create(objs, ignore_conflicts=True)

        elif sheet_name == "碳交易紀錄":
            objs = [
                CarbonTradingRecord(
                    record_index=clean_str(r["交易紀錄表編號"], 10),
                    traded_at=parse_dt(r["交易時間"]),
                    amount=int(r["交易數量"]),
                    unit_price=Decimal(str(r["交易單價"])),
                    is_paid=bool(int(r["是否收款"])),
                    exchange_id=clean_str(r["交易所"], 100),
                    factory_id=clean_str(r["建築編號"], 10),
                )
                for _, r in df.iterrows()
            ]
            CarbonTradingRecord.objects.bulk_create(objs, ignore_conflicts=True)

        elif sheet_name == "感測器資料":
            objs = [
                SensorData(
                    data_index=clean_str(r["資料編號"], 10),
                    timestamp=parse_dt(r["時間戳"]),
                    data_type=clean_str(r["資料型態"], 100),
                    value=Decimal(str(r["數值"])),
                    sensor_id=clean_str(r["感測器編號"], 10),
                )
                for _, r in df.iterrows()
            ]
            SensorData.objects.bulk_create(objs, batch_size=1000, ignore_conflicts=True)

        elif sheet_name == "日誌":
            objs = [
                Log(
                    log_index=clean_str(r["日誌編號"], 10),
                    timestamp=parse_dt(r["時間戳"]),
                    content=clean_str(r["日誌內容"]),
                    sensor_id=clean_str(r["感測器編號"], 10),
                )
                for _, r in df.iterrows()
            ]
            Log.objects.bulk_create(objs, batch_size=1000, ignore_conflicts=True)

        elif sheet_name == "發現":
            objs = [
                Detection(
                    log_id=clean_str(r["日誌編號"], 10),
                    error_id=clean_str(r["異常編號"], 10),
                )
                for _, r in df.iterrows()
            ]
            Detection.objects.bulk_create(objs, ignore_conflicts=True)

        elif sheet_name == "處理":
            objs = [
                Handling(
                    error_id=clean_str(r["異常編號"], 10),
                    employee_id=clean_str(r["員工編號"], 10),
                )
                for _, r in df.iterrows()
            ]
            Handling.objects.bulk_create(objs, ignore_conflicts=True)

        self.stdout.write(self.style.SUCCESS(f"✓ 分頁「{sheet_name}」上傳完成（Excel 共 {len(df)} 筆）"))