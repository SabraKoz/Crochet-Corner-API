#!/bin/bash

rm db.sqlite3
rm -rf ./crochetapi/migrations
python3 manage.py migrate
python3 manage.py makemigrations crochetapi
python3 manage.py migrate crochetapi
python3 manage.py loaddata users
python3 manage.py loaddata tokens

