.PHONY: all prices data page
all: data page
prices: ; python3 scripts/fetch_prices.py
data: ; python3 scripts/build_data.py
page: ; python3 scripts/build_page.py
