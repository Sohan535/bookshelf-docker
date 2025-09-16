#!/bin/sh
# Wait for MongoDB to be ready before starting the app
echo "Waiting for MongoDB..."
# mongo listens on 27017
while ! nc -z mongo 27017; do
  sleep 0.5
done
echo "MongoDB is up — starting server"
exec gunicorn "app:create_app()" --bind 0.0.0.0:5000 --workers 2
