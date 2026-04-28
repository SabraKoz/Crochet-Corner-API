#!/bin/bash

rm db.sqlite3
rm -rf ./crochetapi/migrations
python3 manage.py migrate
python3 manage.py makemigrations crochetapi
python3 manage.py migrate crochetapi
python3 manage.py loaddata users
python3 manage.py loaddata tokens
python3 manage.py loaddata projecttype
python3 manage.py loaddata projectlevel
python3 manage.py loaddata projects
python3 manage.py loaddata projectlike
python3 manage.py loaddata projectcomment
