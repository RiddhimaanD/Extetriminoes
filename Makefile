PYTHON ?= python3
CONFIG ?= game_config.example.json

.PHONY: install run package

install:
	$(PYTHON) -m pip install -r requirements.txt

run:
	PYTHON="$(PYTHON)" ./run_game.sh "$(CONFIG)"

package:
	$(PYTHON) package_source.py
