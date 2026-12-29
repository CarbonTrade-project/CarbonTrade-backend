import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd
import requests

# ================= 設定區 =================
BASE_URL = "http://127.0.0.1:8000/api/v1"
FACTORY_ID = "B000000001"
API_KEY = "fk_RuxkVIPZUM3DC43Pmz1nfFI2CxlL9qjoigNegL-YAa8"
EXCEL_PATH = "../CarbonTrade_sensor_test_1102.xlsx"

# B000000001 目前擁有的感測器清單 (S000000001 ~ S000000014)
VALID_SENSORS = {f"S{i:09d}" for i in range(1, 15)}

# 設為數字（例如 3）只測前幾筆；設為 None 就會上傳 B000000001 的全部資料
DRY_TEST_LIMIT = None

# 同時併發的感測器執行緒數（預設 = 全部 14 顆感測器同時開跑；
# 如果 Neon 資料庫或 runserver 連線數吃緊，可以調降成 5）
MAX_WORKERS = len(VALID_SENSORS)
# ==========================================

HEADERS = {
    "accept": "*/*",
    "Content-Type": "application/json",
    "X-API-Key": API_KEY,
}

# 每個執行緒使用獨立的 requests.Session（確保 thread-safe）
thread_local = threading.local()

# 共用的異常編號對應表，避免兩顆感測器同時引用同一筆 Excel 舊異常時重複建立
error_lock = threading.Lock()
shared_error_map: dict[str, str] = {}

# 終端機列印鎖，避免多執行緒輸出文字互相交錯
print_lock = threading.Lock()


def safe_print(msg: str):
    with print_lock:
        print(msg, flush=True)


def get_session() -> requests.Session:
    if not hasattr(thread_local, "session"):
        s = requests.Session()
        s.headers.update(HEADERS)
        thread_local.session = s
    return thread_local.session


def format_iso_utc(ts) -> str:
    return pd.to_datetime(ts).strftime("%Y-%m-%dT%H:%M:%SZ")


def extract_id(data: dict, keys: list[str]):
    """從 API 回傳的 JSON 中安全取得新編號（相容直接回傳或包在 data 裡）"""
    for k in keys:
        if data.get(k):
            return data[k]
    inner = data.get("data")
    if isinstance(inner, dict):
        for k in keys:
            if inner.get(k):
                return inner[k]
    return None


def simulate_single_sensor(
    sensor_id: str,
    df_sensor_data: pd.DataFrame,
    df_sensor_logs: pd.DataFrame,
    df_detections: pd.DataFrame,
    df_errors_indexed: pd.DataFrame,
) -> dict:
    """
    模擬單一感測器獨立運作：
    不管其他感測器的進度，自己把量測資料、日誌、異常與發現關聯一股腦往後端送。
    """
    session = get_session()
    stats = {"sensor_id": sensor_id, "data_ok": 0, "log_ok": 0, "err_ok": 0, "det_ok": 0, "failed": 0}

    data_url = f"{BASE_URL}/factories/{FACTORY_ID}/sensors/{sensor_id}/data"
    log_url = f"{BASE_URL}/factories/{FACTORY_ID}/sensors/{sensor_id}/logs"
    err_url = f"{BASE_URL}/factories/{FACTORY_ID}/sensors/{sensor_id}/anomalies"
    det_url = f"{BASE_URL}/detection/"

    safe_print(f"[{sensor_id}] 啟動上傳：資料 {len(df_sensor_data)} 筆、日誌 {len(df_sensor_logs)} 筆")

    # 1. 上傳自己的感測器量測資料
    for idx, row in df_sensor_data.iterrows():
        payload = {
            "timestamp": format_iso_utc(row["時間戳"]),
            "data_type": str(row["資料型態"]),
            "value": float(row["數值"]),
        }
        try:
            resp = session.post(data_url, json=payload, timeout=30)
            if resp.status_code == 201:
                stats["data_ok"] += 1
            else:
                stats["failed"] += 1
                safe_print(
                    f"  [{sensor_id}] 資料失敗 row={idx} status={resp.status_code} body={resp.text[:200]}"
                )
        except requests.RequestException as e:
            stats["failed"] += 1
            safe_print(f"  [{sensor_id}] 資料連線錯誤 row={idx}: {e}")

    # 2. 上傳自己的日誌；如果這筆日誌有對應異常，當場建立異常並綁定 Detection
    for idx, row in df_sensor_logs.iterrows():
        old_log_id = str(row["日誌編號"]).strip()
        payload = {
            "timestamp": format_iso_utc(row["時間戳"]),
            "text": str(row["日誌內容"]),
        }
        try:
            resp = session.post(log_url, json=payload, timeout=30)
            if resp.status_code != 201:
                stats["failed"] += 1
                safe_print(
                    f"  [{sensor_id}] 日誌失敗 old_id={old_log_id} status={resp.status_code} body={resp.text[:200]}"
                )
                continue
            stats["log_ok"] += 1
            new_log_id = extract_id(resp.json(), ["log_index", "log_id"])
        except requests.RequestException as e:
            stats["failed"] += 1
            safe_print(f"  [{sensor_id}] 日誌連線錯誤 old_id={old_log_id}: {e}")
            continue

        # 檢查這筆日誌是否有對應的異常紀錄（發現表）
        matched_dets = df_detections[df_detections["日誌編號"] == old_log_id]
        for _, det_row in matched_dets.iterrows():
            old_err_id = str(det_row["異常編號"]).strip()

            # 用 Lock 保護共用對應表，避免兩顆感測器同時重複建立同一個 Excel 舊異常
            with error_lock:
                new_err_id = shared_error_map.get(old_err_id)
                if not new_err_id and old_err_id in df_errors_indexed.index:
                    err_row = df_errors_indexed.loc[old_err_id]
                    if isinstance(err_row, pd.DataFrame):
                        err_row = err_row.iloc[0]
                    err_payload = {
                        "type": str(err_row["異常類型"]),
                        "description": str(err_row["異常描述"]),
                        "event": str(err_row["事件"]),
                        "handling_status": int(err_row["處理情況"]),
                    }
                    try:
                        e_resp = session.post(err_url, json=err_payload, timeout=30)
                        if e_resp.status_code == 201:
                            new_err_id = extract_id(e_resp.json(), ["anomaly_id", "error_index"])
                            if new_err_id:
                                shared_error_map[old_err_id] = new_err_id
                                stats["err_ok"] += 1
                        else:
                            stats["failed"] += 1
                            safe_print(
                                f"  [{sensor_id}] 異常失敗 old_err={old_err_id} status={e_resp.status_code} body={e_resp.text[:200]}"
                            )
                    except requests.RequestException as e:
                        stats["failed"] += 1
                        safe_print(f"  [{sensor_id}] 異常連線錯誤 old_err={old_err_id}: {e}")

            if new_log_id and new_err_id:
                try:
                    d_resp = session.post(
                        det_url,
                        json={"log": new_log_id, "error": new_err_id},
                        timeout=30,
                    )
                    if d_resp.status_code == 201:
                        stats["det_ok"] += 1
                    else:
                        stats["failed"] += 1
                        safe_print(
                            f"  [{sensor_id}] 發現失敗 {new_log_id}<->{new_err_id} status={d_resp.status_code} body={d_resp.text[:200]}"
                        )
                except requests.RequestException as e:
                    stats["failed"] += 1
                    safe_print(f"  [{sensor_id}] 發現連線錯誤: {e}")

    safe_print(
        f"[{sensor_id}] 完成：資料 {stats['data_ok']} / 日誌 {stats['log_ok']} / "
        f"新增異常 {stats['err_ok']} / 發現關聯 {stats['det_ok']} / 失敗 {stats['failed']}"
    )
    return stats


def main():
    start_time = time.time()
    print(f"讀取 Excel: {EXCEL_PATH}")
    df_data = pd.read_excel(EXCEL_PATH, sheet_name="感測器資料")
    df_logs = pd.read_excel(EXCEL_PATH, sheet_name="日誌")
    df_errors = pd.read_excel(EXCEL_PATH, sheet_name="異常")
    df_detections = pd.read_excel(EXCEL_PATH, sheet_name="發現")

    # 統一去除前後空白
    df_data["感測器編號"] = df_data["感測器編號"].astype(str).str.strip()
    df_logs["感測器編號"] = df_logs["感測器編號"].astype(str).str.strip()
    df_logs["日誌編號"] = df_logs["日誌編號"].astype(str).str.strip()
    df_errors["異常編號"] = df_errors["異常編號"].astype(str).str.strip()
    df_detections["日誌編號"] = df_detections["日誌編號"].astype(str).str.strip()
    df_detections["異常編號"] = df_detections["異常編號"].astype(str).str.strip()

    # 只篩選屬於 B000000001 (S000000001 ~ S000000014) 的資料
    df_data = df_data[df_data["感測器編號"].isin(VALID_SENSORS)]
    df_logs = df_logs[df_logs["感測器編號"].isin(VALID_SENSORS)]
    b1_log_ids = set(df_logs["日誌編號"])
    df_detections = df_detections[df_detections["日誌編號"].isin(b1_log_ids)]
    b1_error_ids = set(df_detections["異常編號"])
    df_errors = df_errors[df_errors["異常編號"].isin(b1_error_ids)]

    if DRY_TEST_LIMIT:
        df_detections = df_detections.head(DRY_TEST_LIMIT)
        needed_logs = set(df_detections["日誌編號"])
        needed_errors = set(df_detections["異常編號"])
        df_logs = df_logs[df_logs["日誌編號"].isin(needed_logs)]
        df_errors = df_errors[df_errors["異常編號"].isin(needed_errors)]
        df_data = df_data.head(DRY_TEST_LIMIT)

    if df_data.empty and df_logs.empty:
        print("找不到屬於 B000000001 的可上傳資料，請確認 Excel 內容。")
        return

    df_errors_indexed = df_errors.drop_duplicates(subset=["異常編號"]).set_index("異常編號")
    active_sensors = sorted(set(df_data["感測器編號"]) | set(df_logs["感測器編號"]))

    print(
        f"準備啟動 {len(active_sensors)} 顆感測器同時併發上傳（workers={MAX_WORKERS}）\n"
        f"總計：資料 {len(df_data)} 筆、日誌 {len(df_logs)} 筆、異常 {len(df_errors_indexed)} 筆、發現 {len(df_detections)} 筆\n"
    )

    total = {"data_ok": 0, "log_ok": 0, "err_ok": 0, "det_ok": 0, "failed": 0}
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = [
            executor.submit(
                simulate_single_sensor,
                sensor_id,
                df_data[df_data["感測器編號"] == sensor_id],
                df_logs[df_logs["感測器編號"] == sensor_id],
                df_detections,
                df_errors_indexed,
            )
            for sensor_id in active_sensors
        ]
        for f in as_completed(futures):
            res = f.result()
            for k in total:
                total[k] += res[k]

    elapsed = time.time() - start_time
    print("\n================ 執行摘要 ================")
    print(f"總耗時：{elapsed:.2f} 秒")
    print(f"成功上傳感測器資料：{total['data_ok']} 筆")
    print(f"成功上傳日誌：      {total['log_ok']} 筆")
    print(f"成功建立異常：      {total['err_ok']} 筆")
    print(f"成功建立發現關聯：  {total['det_ok']} 筆")
    print(f"失敗總數：          {total['failed']} 筆")
    print("==========================================")


if __name__ == "__main__":
    main()