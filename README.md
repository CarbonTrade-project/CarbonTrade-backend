#### 環境
安裝UV Package manager
```bash
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
$env:Path = "C:\Users\yein8\.local\bin;$env:Path"
```

使用別人已建好的
```bash
uv sync
```

#### 執行
開server
```bash
uv run python manage.py runserver
```

後台: http://127.0.0.1:8000/admin/

web: http://127.0.0.1:8000/api/...

Swagger: http://127.0.0.1:8000/api/docs/


Django 標準做法，透過 ORM 自動轉換成 SQL 建表
- 偵測 models.py 變更並產生遷移檔案 (會在 core/migrations/ 產生 0001_initial.py)
```bash
uv run python manage.py makemigrations
```
- 實際連線至 Neon 執行 CREATE TABLE 建表
```bash
uv run python manage.py migrate
```

#### 專案架構
```text
CarbonTrade-backend/
├── config/                  # Django 專案全域設定與入口
├── core/                    # 主要後端應用程式（資料模型與所有 API）
│   ├── common/              # 共用邏輯（基礎 Controller、分頁工具）
│   ├── migrations/          # Django ORM 資料庫遷移檔
│   └── routers/             # 依業務領域切分的 API 模組
│       ├── facility/        # 廠房與員工管理
│       ├── monitoring/      # 感測器、感測數據與日誌
│       ├── incident/        # 異常事件與處理紀錄
│       └── trading/         # 交易所與碳交易紀錄
├── src/carbontrade_backend/ # uv 初始化預設留存的套件殼層（目前僅有 hello main）
├── manage.py                # Django CLI 入口
├── pyproject.toml / uv.lock # uv 依賴設定與鎖定檔
└── .env / .env.example      # 環境變數（如 DATABASE_URL）
```

---

自己建構環境
```bash
uv init --no-readme
uv add django "psycopg[binary]" dj-database-url python-dotenv
```

初始化Django template
```bash
uv run django-admin startproject config .
```