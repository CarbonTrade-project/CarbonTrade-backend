# Facility Router (`core/routers/facility/`)

此模組負責管理「工廠 (`Factory`)」與「員工 (`Employee`)」相關的 RESTful API 路由、請求處理、資料序列化與 Swagger 文件範例，統一掛載於 `/api/` 路徑之下。

## 檔案結構說明

| 檔案 | 說明 |
| :--- | :--- |
| `__init__.py` | Python 套件標記檔，讓 `facility` 可作為模組匯入並供 `dependency-injector` 自動掃描 (`wiring_config`)。 |
| `urls.py` | 定義本模組的 URL 路由規則，對應至 `views.py` 的 API View。 |
| `views.py` | 實作工廠與員工的 CRUD API View，並透過 `@inject` 注入 `BaseTableController` 處理查詢過濾與分頁。 |
| `serializers.py` | 定義 `FactorySerializer` 與 `EmployeeSerializer`，並綁定 `swagger_examples.py` 提供的 OpenAPI 範例。 |
| `swagger_examples.py` | 定義 `drf-spectacular` 使用的 `OpenApiExample` 請求範例 (`FACTORY_EXAMPLES`、`EMPLOYEE_EXAMPLES`)。 |

---

## 各檔案詳細內容

### 1. `urls.py`
掛載於 `/api/` 後的完整端點：
- `/api/factorys/` → `FactoryListAPIView`
- `/api/factorys/<int:pk>/` → `FactoryDetailAPIView`
- `/api/employees/` → `EmployeeListAPIView`
- `/api/employees/<int:pk>/` → `EmployeeDetailAPIView`

### 2. `views.py`
- **`FactoryListAPIView`**
  - `GET /api/factorys/`：取得工廠列表，支援透過查詢參數（`factory_index`、`name`、`purpose`）與 `BaseTableController.filter_queryset` 過濾，並搭配 `paginate_queryset` 分頁（預設 `page=1`、`limit=50`）。
  - `POST /api/factorys/`：新增工廠資料。
- **`FactoryDetailAPIView`**
  - `GET /api/factorys/<int:pk>/`：查詢單一工廠資料。
  - `PUT /api/factorys/<int:pk>/`：完整更新單一工廠資料。
  - `PATCH /api/factorys/<int:pk>/`：部分更新單一工廠資料。
  - `DELETE /api/factorys/<int:pk>/`：刪除單一工廠資料。
- **`EmployeeListAPIView`**
  - `GET /api/employees/`：取得員工列表，透過 `BaseTableController.filter_queryset` 與 `paginate_queryset` 支援動態篩選與分頁。
  - `POST /api/employees/`：新增員工資料。
- **`EmployeeDetailAPIView`**
  - `GET /api/employees/<int:pk>/`：查詢單一員工資料。
  - `PUT /api/employees/<int:pk>/`：完整更新單一員工資料。
  - `DELETE /api/employees/<int:pk>/`：刪除單一員工資料。

### 3. `serializers.py`
對應 `core.models` 中的 `Factory` 與 `Employee` 模型：
- **`FactorySerializer`**：序列化欄位包含 `factory_index`、`name`、`address`、`purpose`、`remaining_carbon_quota`，並套用 `FACTORY_EXAMPLES`。
- **`EmployeeSerializer`**：序列化欄位包含 `employee_index`、`name`、`title`、`phone`、`factory`（外鍵對應 `Factory.factory_index`），並套用 `EMPLOYEE_EXAMPLES`。

### 4. `swagger_examples.py`
提供 Swagger UI (`/api/docs/`) 顯示與測試用的真實資料集範例：
- `FACTORY_EXAMPLES`：以 `B000000001`（晶昇半導體廠）為範例。
- `EMPLOYEE_EXAMPLES`：以 `P000000001`（Grace，廠長，所屬工廠 `B000000001`）為範例。
