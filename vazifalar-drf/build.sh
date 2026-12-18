#!/usr/bin/env bash
# Render har deploy'da shu faylni ishga tushiradi
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate
python manage.py seed
