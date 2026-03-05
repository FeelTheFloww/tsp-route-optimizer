#!/bin/bash

python -m venv ./venv/
source venv/bin/activate
pip install flask
pip install heapq
deactivate
echo "setup terminé"