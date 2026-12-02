#!/bin/bash
# Azure App Service start script.
# Database aur photos /home/data me rakhte hain (Azure par sirf /home restart ke baad bachta hai).
cd "$(dirname "$0")"
export DATA_DIR="${DATA_DIR:-/home/data}"
mkdir -p "$DATA_DIR/uploads/scans" "$DATA_DIR/uploads/feedback" "$DATA_DIR/uploads/posts"
rm -rf static/uploads
ln -sfn "$DATA_DIR/uploads" static/uploads
# 1 worker: dono TensorFlow model ek hi process me load hon, RAM bache
exec gunicorn --bind=0.0.0.0:${PORT:-8000} --timeout 600 --workers 1 --threads 4 app:app
