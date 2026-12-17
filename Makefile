.PHONY: all prices data page clean-worktrees
all: data page
prices: ; python3 scripts/fetch_prices.py
data: ; python3 scripts/build_data.py
page: ; python3 scripts/build_page.py
clean-worktrees: ; bash scripts/clean_worktrees.sh $(ARGS)
