建立虛擬環境
```bash
python -m venv CT_backend
```

Windows 系統請輸入：
```bash
CT_backend\Scripts\activate
```
macOS / Linux 系統請輸入：
```bash
source CT_backend/bin/activate
```

環境初始化
```bash
pip install django
pip install "psycopg[binary]" dj-database-url python-dotenv
django-admin startproject config .
```

Django 標準做法，透過 ORM 自動轉換成 SQL 建表
- 偵測 models.py 變更並產生遷移檔案 (會在 core/migrations/ 產生 0001_initial.py)
```bash
python manage.py makemigrations
```
- 實際連線至 Neon 執行 CREATE TABLE 建表
```bash
python manage.py migrate
```

### 執行
開server: python manage.py runserver

後台: http://127.0.0.1:8000/admin/
帳密皆為admin

web: http://127.0.0.1:8000/api/items/
