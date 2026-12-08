# Monitoring Router (`core/routers/monitoring/`)

此模組負責管理「感測器 (`Sensor`)」、「感測數據 (`SensorData`)」與「監測日誌 (`Log`)」相關的 API 路由、查詢過濾、序列化與 Swagger 文件範例，統一掛載於 `/api/` 路徑之下。

## 檔案結構說明

| 檔案 | 說明 |
| :--- | :--- |
| `__init__.py` | Python 套件標記檔，讓 `monitoring` 可作為模組匯入並供 `dependency-injector` 自動掃描 (`wiring_config`)。 |
| `urls.py` | 定義本模組的 URL 路由規則，對應至 `views.py` 的 API View。 |
| `views.py` | 實作感測器 CRUD 與感測數據、日誌唯讀列表查詢的 API View，並透過 `@inject` 注入 `BaseTableController`。 |
| `serializers.py` | 定義 `SensorSerializer`、`SensorDataSerializer` 與 `LogSerializer`，並綁定 `swagger_examples.py` 的 OpenAPI 範例。 |
| `swagger_examples.py` | 定義 `drf-spectacular` 使用的 `OpenApiExample` 範例（`SENSOR_EXAMPLES`、`SENSOR_DATA_EXAMPLES`、`LOG_EXAMPLES`）。 |

---

## 各檔案詳細內容

### 1. `urls.py`
掛載於 `/api/` 後的完整端點：
- `/api/sensors/` → `SensorListAPIView`
- `/api/sensors/<int:pk>/` → `SensorDetailAPIView`
- `/api/sensor_datas/` → `SensorDataListAPIView`
- `/api/logs/` → `LogListAPIView`

### 2. `views.py`
- **`SensorListAPIView`**
  - `GET /api/sensors/`：取得感測器列表，透過 `BaseTableController.filter_queryset` 與 `paginate_queryset` 支援查詢過濾與分頁。
  - `POST /api/sensors/`：新增感測器資料。
- **`SensorDetailAPIView`**
  - `GET /api/sensors/<int:pk>/`：查詢單一感測器資料。
  - `PUT /api/sensors/<int:pk>/`：完整更新單一感測器資料。
  - `DELETE /api/sensors/<int:pk>/`：刪除單一感測器資料。
- **`SensorDataListAPIView`**
  - `GET /api/sensor_datas/`：取得感測數據列表（唯讀），支援透過 `BaseTableController.filter_queryset` 過濾與 `paginate_queryset` 分頁。
- **`LogListAPIView`**
  - `GET /api/logs/`：取得監測日誌列表（唯讀），支援透過 `BaseTableController.filter_queryset` 過濾與 `paginate_queryset` 分頁。

### 3. `serializers.py`
對應 `core.models` 中的 `Sensor`、`SensorData` 與 `Log` 模型：
- **`SensorSerializer`**：序列化 `sensor_index`、`brand_model`、`data_range`、`remark`、`factory`（外鍵對應 `Factory.factory_index`），並套用 `SENSOR_EXAMPLES`。
- **`SensorDataSerializer`**：序列化 `data_index`、`timestamp`、`data_type`、`value`、`sensor`（外鍵對應 `Sensor.sensor_index`），並套用 `SENSOR_DATA_EXAMPLES`。
- **`LogSerializer`**：序列化 `log_index`、`timestamp`、`content`、`sensor`（外鍵對應 `Sensor.sensor_index`），並套用 `LOG_EXAMPLES`。

### 4. `swagger_examples.py`
提供 Swagger UI (`/api/docs/`) 使用的真實資料集範例：
- `SENSOR_EXAMPLES`：以 `S000000001`（`Schneider PowerLogic PM5560`，所屬工廠 `B000000001`）為範例。
- `SENSOR_DATA_EXAMPLES`：以 `D000000001`（`2026-11-01T00:00:00Z`、`Historical Electricity Load (kW)`、`2112.8700`）為範例。
- `LOG_EXAMPLES`：以 `L000000001`（`2026-11-01T02:00:00Z`、感測器 `S000000001` 電力品質紀錄）為範例。
