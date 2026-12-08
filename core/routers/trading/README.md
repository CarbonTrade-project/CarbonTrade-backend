# Trading Router (`core/routers/trading/`)

此模組負責管理「碳權交易所 (`Exchange`)」與「碳權交易紀錄 (`CarbonTradingRecord`)」的 API 路由、交易業務邏輯（含工廠剩餘碳權額度扣減）、序列化與 Swagger 文件範例，統一掛載於 `/api/` 路徑之下。

## 檔案結構說明

| 檔案 | 說明 |
| :--- | :--- |
| `__init__.py` | Python 套件標記檔，讓 `trading` 可作為模組匯入並供 `dependency-injector` 自動掃描 (`wiring_config`)。 |
| `urls.py` | 定義本模組的 URL 路由規則，對應至 `views.py` 的 API View。 |
| `views.py` | 實作交易所與碳權交易紀錄的 API View，分別注入 `BaseTableController` 與 `CarbonTradeController`。 |
| `controllers.py` | 實作繼承自 `BaseTableController` 的 `CarbonTradeController`，在資料庫交易內建立交易紀錄並同步更新工廠碳權餘額。 |
| `serializers.py` | 定義 `ExchangeSerializer` 與 `CarbonTradingRecordSerializer`，並綁定 `swagger_examples.py` 的 OpenAPI 範例。 |
| `swagger_examples.py` | 定義 `drf-spectacular` 使用的 `OpenApiExample` 請求範例（`EXCHANGE_EXAMPLES`、`CARBON_TRADING_RECORD_EXAMPLES`）。 |

---

## 各檔案詳細內容

### 1. `urls.py`
掛載於 `/api/` 後的完整端點：
- `/api/exchanges/` → `ExchangeListAPIView`
- `/api/carbon_trading_records/` → `CarbonTradingRecordListAPIView`
- `/api/carbon_trading_records/<int:pk>/` → `CarbonTradingRecordDetailAPIView`

### 2. `views.py`
- **`ExchangeListAPIView`**
  - `GET /api/exchanges/`：取得碳權交易所列表，注入 `BaseTableController` 處理查詢過濾，並搭配 `paginate_queryset` 分頁。
  - `POST /api/exchanges/`：新增交易所資料。
- **`CarbonTradingRecordListAPIView`**
  - `GET /api/carbon_trading_records/`：取得碳權交易紀錄列表，注入 `CarbonTradeController` 處理查詢過濾，並搭配 `paginate_queryset` 分頁。
  - `POST /api/carbon_trading_records/`：驗證請求資料後，呼叫 `controller.execute_trade(serializer)` 執行交易寫入與額度扣減。
- **`CarbonTradingRecordDetailAPIView`**
  - `GET /api/carbon_trading_records/<int:pk>/`：查詢單筆碳權交易紀錄。
  - `PATCH /api/carbon_trading_records/<int:pk>/`：部分更新單筆碳權交易紀錄（例如更新 `is_paid` 付款狀態）。

### 3. `controllers.py`
- **`CarbonTradeController(BaseTableController)`**
  - 透過 `core/containers.py` 中的 `Container.carbon_trade_controller` 提供依賴注入。
  - `execute_trade(self, serializer)` 使用 `@transaction.atomic` 確保原子性：儲存 `CarbonTradingRecord` 後，從對應 `factory.remaining_carbon_quota` 扣除 `record.amount` 並儲存更新後的工廠資料。

### 4. `serializers.py`
對應 `core.models` 中的 `Exchange` 與 `CarbonTradingRecord` 模型：
- **`ExchangeSerializer`**：序列化 `name`、`country`、`currency`，並套用 `EXCHANGE_EXAMPLES`。
- **`CarbonTradingRecordSerializer`**：序列化 `record_index`、`traded_at`、`amount`、`unit_price`、`is_paid`、`exchange`（外鍵對應 `Exchange.name`）、`factory`（外鍵對應 `Factory.factory_index`），並套用 `CARBON_TRADING_RECORD_EXAMPLES`。

### 5. `swagger_examples.py`
提供 Swagger UI (`/api/docs/`) 顯示與測試用的真實資料集範例：
- `EXCHANGE_EXAMPLES`：收錄 `臺灣碳權交易所（TCX）`（臺灣、`TWD`）與 `Xpansiv`（美國、`USD`）兩筆範例。
- `CARBON_TRADING_RECORD_EXAMPLES`：收錄 `T000000001`（`Xpansiv`、`B000000008`）與 `T000000002`（`臺灣碳權交易所（TCX）`、`B000000007`）兩筆範例。
