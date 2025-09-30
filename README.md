# Orders Project

Small Django + DRF service for order management.

## Quick setup (local, sqlite)

1. Create virtualenv and activate:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```

2. Install deps:
   ```bash
   pip install -r requirements.txt
   ```

3. Apply migrations and create superuser:
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

4. Run server:
   ```bash
   python manage.py runserver
   ```

API:
- Register: POST /api/auth/register/
- Token: POST /api/auth/token/
- Products: /api/products/
- Orders: /api/orders/
- Swagger: /api/docs/


## Postman

A `postman_collection.json` file is included in the repo. Import it into Postman and set the `{{base_url}}` variable (e.g. http://127.0.0.1:8000). Set `{{admin_token}}` and `{{user_token}}` after obtaining tokens.

## Celery (optional)

To enable background email sending with Celery:

1. Install and run Redis (or other broker). Example with Redis:
   ```bash
   # on Linux (if installed)
   redis-server
   ```

2. Start a Celery worker from project root:
   ```bash
   celery -A orders_project worker --loglevel=info
   ```

Order creation enqueues a `send_order_created_email` task. By default email backend is console, so emails will print to the Django runserver console.

