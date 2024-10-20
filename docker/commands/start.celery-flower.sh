#!/bin/bash
set -o errexit
set -o pipefail
set -o nounset

celery -A app --broker=$CELERY_BROKER_URL flower -l info --port=5555 --basic_auth=$CELERY_FLOWER_USER:$CELERY_FLOWER_PASSWORD
