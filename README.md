### Final Project

Network monitoring and anomoly detection dashboard, uses sqlite3 database to store and process data

Based on [this tutorial](https://flask.palletsprojects.com/en/stable/tutorial/), linux required

No AI was used in the creation of this work.

#### Setup

#### Podman/Docker (recommended)

Ensure Podman (or Docker) is installed
```
sudo apt-get install podman podman-compose
```

Spin up containers
```
git clone https://github.com/SabrinaIsHere/AnomalyDetectionDashboard
cd AnomalyDetectionDashboard
sudo podman-compose up
```

#### Manual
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
grant all privileges on anomaly_detector.* to 'ad'@'localhost'
exit
```

Execute schema
```
sudo mariadb -u ad -pad anomaly_detector < anomaly_detector/schema.sql
```

Start flask server
```
flask --app anomaly_detector run
```

### Finally

Go to http://localhost:5000, log in with 'admin' for both username and password

### Known Issues
Sometimes `sudo podman compose up` won't start certain containers or will start them out of order, try again and this typiucally goes away.
