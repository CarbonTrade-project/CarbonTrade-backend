
pip install django
django-admin startproject config .
pip install "psycopg[binary]" dj-database-url python-dotenv

# Django 標準做法，透過 ORM 自動轉換成 SQL 建表
偵測 models.py 變更並產生遷移檔案 (會在 core/migrations/ 產生 0001_initial.py)
python manage.py makemigrations
實際連線至 Neon 執行 CREATE TABLE 建表
python manage.py migrate

開server: python manage.py runserver

後台: http://127.0.0.1:8000/admin/
帳密皆為admin

web: http://127.0.0.1:8000/api/items/
