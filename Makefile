run:
	python3 main.py

clean:
	rm -rf agents/__pycache__
	rm -rf database/__pycache__
	rm -rf enums/__pycache__
	rm -rf fuzzy/__pycache__
	rm -rf models/__pycache__
	rm -rf utils/__pycache__
	rm -rf __pycache__
	rm database.sqlite