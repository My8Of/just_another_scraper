#!/bin/bash
PAGINAS=(10 20 50 100 200)

for val in "${PAGINAS[@]}"; do
  docker run -d \
    --name "crawler_batch_$val" \
    -e PAGES_TO_FETCH=$val \
    c_gist:latest
done
