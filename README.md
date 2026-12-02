### Final Project

Network monitoring and anomaly detection dashboard, uses mariadb to store and process data and scapy to sniff traffic. Containerized with podman. Strongly recommended that a reverse proxy is used when deploying, i.e. caddy.

Based on [this tutorial](https://flask.palletsprojects.com/en/stable/tutorial/)

Only tested on linux.

No AI was used in the creation of this work.

#### Setup

Ensure that switch is mirroring traffic to ethernet port or that wifi interface is connected, and that either are in promiscuous mode
```
ip a
sudo ip link set [interface] promisc on
```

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
Similarly there may be database errors when the webserver initializes, restart and it will likely go away.
