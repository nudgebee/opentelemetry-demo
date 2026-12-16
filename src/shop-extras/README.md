# shop-extras

Small Python services that sit next to the main shop. Each service is a single `app.py` run with
`opentelemetry-instrument python app.py`; configuration comes from environment variables or a mounted
`/etc/app/config` directory.
