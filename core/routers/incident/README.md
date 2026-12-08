# Incident Router (`core/routers/incident/`)

此模組負責管理「異常事件 (`Error`)」、「異常偵測關聯 (`Detection`)」與「異常處理指派 (`Handling`)」的 API 路由、資料驗證與 Swagger 文件範例，統一掛載於 `/api/` 路徑之下。

## 檔案結構說明

| 檔案 | 說明 |
| :--- | :--- |
| `__init__.py` | Python 套件標記檔，讓 `incident` 可作為模組匯入並供 `dependency-injector` 自動掃描 (`wiring_config`)。 |
| `urls.py` | 定義本模組的 URL 路由規則，對應至 `views.py` 的 API View。 |
| `views.py` | 實作異常事件、偵測關聯與處理紀錄的 API View，並透過 `@inject` 注入 `BaseTableController` 處理查詢過濾與分頁。 |
| `serializers.py` | 定義 `ErrorSerializer`、`DetectionSerializer` 與 `HandlingSerializer`，並綁定 `swagger_examples.py` 的 OpenAPI 範例。 |
| `swagger_examples.py` | 定義 `drf-spectacular` 使用的 `OpenApiExample` 請求範例（`ERROR_EXAMPLES`、`DETECTION_EXAMPLES`、`HANDLING_EXAMPLES`）。 |

---

## 各檔案詳細內容

### 1. `urls.py`
掛載於 `/api/` 後的完整端點：
- `/api/errors/` → `ErrorListAPIView`
- `/api/errors/<int:pk>/` → `ErrorDetailAPIView`
- `/api/detection/` → `DetectionListAPIView`
- `/api/handling/` → `HandlingListAPIView`

### 2. `views.py`
- **`ErrorListAPIView`**
  - `GET /api/errors/`：取得異常事件列表，透過 `BaseTableController.filter_queryset` 與 `paginate_queryset` 支援條件過濾與分頁。
  - `POST /api/errors/`：新增異常事件紀錄。
- **`ErrorDetailAPIView`**
  - `GET /api/errors/<int:pk>/`：查詢單一異常事件。
  - `PATCH /api/errors/<int:pk>/`：部分更新單一異常事件（例如更新 `is_handled` 處理狀態）。
- **`DetectionListAPIView`**
  - `GET /api/detection/`：取得日誌與異常事件關聯列表，支援過濾與分頁。
  - `POST /api/detection/`：建立日誌 (`Log`) 與異常 (`Error`) 的偵測關聯。
- **`HandlingListAPIView`**
  - `GET /api/handling/`：取得異常事件與員工處理關聯列表，支援過濾與分頁。
  - `POST /api/handling/`：建立異常 (`Error`) 與處理員工 (`Employee`) 的指派關聯。

### 3. `serializers.py`
對應 `core.models` 中的 `Error`、`Detection` 與 `Handling` 模型：
- **`ErrorSerializer`**：序列化 `error_index`、`error_type`、`description`、`event`、`is_handled`，並套用 `ERROR_EXAMPLES`。
- **`DetectionSerializer`**：序列化 `log`（外鍵對應 `Log.log_index`）與 `error`（外鍵對應 `Error.error_index`），模型具備 `(log, error)` 複合唯一限制，套用 `DETECTION_EXAMPLES`。
- **`HandlingSerializer`**：序列化 `error`（外鍵對應 `Error.error_index`）與 `employee`（外鍵對應 `Employee.employee_index`），模型具備 `(error, employee)` 複合唯一限制，套用 `HANDLING_EXAMPLES`。

### 4. `swagger_examples.py`
提供 Swagger UI (`/api/docs/`) 顯示與測試用的真實資料集範例：
- `ERROR_EXAMPLES`：以 `E000000001`（`資料範圍`、`Voltage Level大於250`）為範例。
- `DETECTION_EXAMPLES`：以 `L000000177` 偵測對應 `E000000001` 為範例。
- `HANDLING_EXAMPLES`：以 `E000000001` 指派給 `P000000032` 處理為範例。
