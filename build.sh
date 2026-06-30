#!/usr/bin/env bash
# exit on error
set -o errexit

pip install -r requirements.txt

python manage.py collectstatic --no-input
python manage.py migrate --no-input
python manage.py import_amazon_products --curated
python manage.py import_walmart_products
python manage.py seed_categories
python manage.py seed_blogs
python manage.py refresh_product_images
python manage.py fix_images
