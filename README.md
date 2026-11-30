### Final Project

Network monitoring and anomoly detection dashboard, uses sqlite3 database to store and process data

Based on [this tutorial](https://flask.palletsprojects.com/en/stable/tutorial/), linux required

No AI was used in the creation of this work.

#### Setup
Creates and activates a virtual environment, installs dependencies, grants interpreter scraping permissions  
*Note: The modified interpreter should be the virtual environment's, not the system wide*
```
python3 -m venv .venv
. ./.venv/bin/activate
pip install -e .
sudo setcap 'cap_net_raw=eip' .venv/bin/python
```
Ensure MariaDB is installed and running
```
sudo apt-get install mariadb
sudo systemctl start mariadb
```

Create Database & User
```
sudo mariadb -u root -p
create database anomaly_detector;
create user ad@localhost identified by 'ad';
exit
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

Go to http://localhost:5000, log in with 'admin' for both username and password
