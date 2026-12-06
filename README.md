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


Django 標準做法，透過 ORM 自動轉換成 SQL 建表
- 偵測 models.py 變更並產生遷移檔案 (會在 core/migrations/ 產生 0001_initial.py)
```bash
uv run python manage.py makemigrations
```
- 實際連線至 Neon 執行 CREATE TABLE 建表
```bash
uv run python manage.py migrate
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