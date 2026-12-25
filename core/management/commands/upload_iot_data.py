import pandas as pd
import requests

# ================= 設定區 =================
BASE_URL = "http://127.0.0.1:8000/api/v1"
FACTORY_ID = "B000000001"
API_KEY = "在這裡填入你的_X-API-Key"
EXCEL_PATH = "CarbonTrade_sensor_test_1102.xlsx"

# 為了避免一開始一次灌 1 萬多筆等太久，可以先設 True 測試前 3 筆
# 確認沒問題後改成 False 就會全部上傳
DRY_TEST_LIMIT = None  # 例如填 5 代表每張表只傳前 5 筆；填 None 代表全部傳
# ==========================================

HEADERS = {
    "accept": "*/*",
    "Content-Type": "application/json",
    "X-API-Key": API_KEY,
}

# 用 Session 複用 HTTP 連線，傳 1 萬筆會快非常多
session = requests.Session()
session.headers.update(HEADERS)


def format_iso_utc(ts) -> str:
    """將 Excel 時間轉成 API 需要的 ISO 8601 UTC 字串"""
    return pd.to_datetime(ts).strftime("%Y-%m-%dT%H:%M:%SZ")


def upload_sensor_data(df: pd.DataFrame):
    print(f"\n[1/4] 開始上傳「感測器資料」，共 {len(df)} 筆...")
    success = 0
    for idx, row in df.iterrows():
        sensor_id = str(row["感測器編號"]).strip()
        url = f"{BASE_URL}/factories/{FACTORY_ID}/sensors/{sensor_id}/data"
        payload = {
            "timestamp": format_iso_utc(row["時間戳"]),
            "data_type": str(row["資料型態"]),
            "value": float(row["數值"]),
        }
        resp = session.post(url, json=payload)
        if resp.status_code == 201:
            success += 1
        else:
            print(f"  [失敗] row={idx} sensor={sensor_id} status={resp.status_code} body={resp.text}")
            break
        if (idx + 1) % 500 == 0:
            print(f"  已上傳 {idx + 1} / {len(df)} 筆...")
    print(f"[1/4] 完成！成功 {success} 筆")


def upload_logs(df: pd.DataFrame) -> dict:
    """上傳日誌，並回傳 {Excel舊日誌編號: API新日誌編號} 對照表"""
    print(f"\n[2/4] 開始上傳「日誌」，共 {len(df)} 筆...")
    log_id_map = {}
    for idx, row in df.iterrows():
        old_id = str(row["日誌編號"]).strip()
        sensor_id = str(row["感測器編號"]).strip()
        url = f"{BASE_URL}/factories/{FACTORY_ID}/sensors/{sensor_id}/logs"
        payload = {
            "timestamp": format_iso_utc(row["時間戳"]),
            "text": str(row["日誌內容"]),
        }
        resp = session.post(url, json=payload)
        if resp.status_code == 201:
            data = resp.json()
            # 相容不同回傳格式（直接回傳 dict 或包在 data 裡）
            new_id = data.get("log_index") or data.get("log_id")
            if not new_id and isinstance(data.get("data"), dict):
                new_id = data["data"].get("log_index") or data["data"].get("log_id")
            log_id_map[old_id] = new_id
        else:
            print(f"  [失敗] row={idx} old_id={old_id} status={resp.status_code} body={resp.text}")
            break
        if (idx + 1) % 200 == 0:
            print(f"  已上傳 {idx + 1} / {len(df)} 筆...")
    print(f"[2/4] 完成！成功 {len(log_id_map)} 筆")
    return log_id_map


def upload_errors(df: pd.DataFrame, default_sensor_id: str) -> dict:
    """上傳異常，並回傳 {Excel舊異常編號: API新異常編號} 對照表"""
    print(f"\n[3/4] 開始上傳「異常」，共 {len(df)} 筆...")
    error_id_map = {}
    url = f"{BASE_URL}/factories/{FACTORY_ID}/sensors/{default_sensor_id}/anomalies"
    for idx, row in df.iterrows():
        old_id = str(row["異常編號"]).strip()
        payload = {
            "type": str(row["異常類型"]),
            "description": str(row["異常描述"]),
            "event": str(row["事件"]),
            "handling_status": int(row["處理情況"]),
        }
        resp = session.post(url, json=payload)
        if resp.status_code == 201:
            data = resp.json()
            new_id = data.get("anomaly_id") or data.get("error_index")
            if not new_id and isinstance(data.get("data"), dict):
                new_id = data["data"].get("anomaly_id") or data["data"].get("error_index")
            error_id_map[old_id] = new_id
            print(f"  {old_id} -> {new_id}")
        else:
            print(f"  [失敗] row={idx} old_id={old_id} status={resp.status_code} body={resp.text}")
            break
    print(f"[3/4] 完成！成功 {len(error_id_map)} 筆")
    return error_id_map


def upload_detections(df: pd.DataFrame, log_id_map: dict, error_id_map: dict):
    print(f"\n[4/4] 開始上傳「發現」，共 {len(df)} 筆...")
    url = f"{BASE_URL}/detection/"
    success = 0
    for idx, row in df.iterrows():
        old_log_id = str(row["日誌編號"]).strip()
        old_err_id = str(row["異常編號"]).strip()

        new_log_id = log_id_map.get(old_log_id)
        new_err_id = error_id_map.get(old_err_id)
        if not new_log_id or not new_err_id:
            print(f"  [略過] 找不到對應新編號: {old_log_id}->{new_log_id}, {old_err_id}->{new_err_id}")
            continue

        payload = {
            "log": new_log_id,
            "error": new_err_id,
        }
        resp = session.post(url, json=payload)
        if resp.status_code == 201:
            success += 1
            print(f"  已建立關聯: {new_log_id} <-> {new_err_id}")
        else:
            print(f"  [失敗] row={idx} status={resp.status_code} body={resp.text}")
            break
    print(f"[4/4] 完成！成功 {success} 筆")


def main():
    print(f"讀取 Excel: {EXCEL_PATH}")
    df_data = pd.read_excel(EXCEL_PATH, sheet_name="感測器資料")
    df_logs = pd.read_excel(EXCEL_PATH, sheet_name="日誌")
    df_errors = pd.read_excel(EXCEL_PATH, sheet_name="異常")
    df_detections = pd.read_excel(EXCEL_PATH, sheet_name="發現")

    if DRY_TEST_LIMIT:
        df_data = df_data.head(DRY_TEST_LIMIT)
        df_logs = df_logs.head(DRY_TEST_LIMIT)
        df_errors = df_errors.head(DRY_TEST_LIMIT)
        df_detections = df_detections.head(DRY_TEST_LIMIT)

    # 異常 API 路徑需要帶一個該工廠下的 sensor_id（先用日誌第一筆的感測器）
    default_sensor_id = str(df_logs.iloc[0]["感測器編號"]).strip()

    upload_sensor_data(df_data)
    log_id_map = upload_logs(df_logs)
    error_id_map = upload_errors(df_errors, default_sensor_id)
    upload_detections(df_detections, log_id_map, error_id_map)

    print("\n全部流程執行完畢！")


if __name__ == "__main__":
    main()