MiniSchool (upgraded) - ready-to-run Django example with full auth and Bootstrap 5.

Run:
1. python -m venv venv
2. source venv/bin/activate  # or venv\Scripts\activate on Windows
3. pip install -r requirements.txt
4. python manage.py migrate
5. python manage.py createsuperuser
6. python manage.py loaddata sample_data.json  # optional
7. python manage.py runserver
