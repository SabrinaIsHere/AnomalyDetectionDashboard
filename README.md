### Final Project

Network monitoring and anomoly detection dashboard, uses sqlite3 database to store and process data

Heavily based on [this tutorial](https://flask.palletsprojects.com/en/stable/tutorial/)

#### Setup
Creates and activates a virtual environment, installs dependencies, grants interpreter scraping permissions
Note: The modified interpreter should be the virtual environment's, not the system wide
```
python3 -m venv .venv
. ./.venv/bin/activate
pip install -e .
sudo setcap 'cap_net_raw=eip' .venv/bin/python
```

#### Commands

Initialize the database
```
flask --app anomaly_detector init-db
```

Start server
```
flask --app anomaly_detector run
```
```
uv run flask --app anomaly_detector run
```
