# Run by the docker container

# Start database
#nohup sh -c mariadbd-safe
systemctl enable mariadb
systemctl start mariadb

mariadb -u root -p -e "create database anomaly_detector;"
mariadb -u root -p -e "create user ad@localhost identified by 'ad';"
mariadb -u root -p -e "grant all privileges on anomaly_detector.* to 'ad'@'localhost'"
mariadb -u ad -pad anomaly_detector < anomaly_detector/schema.sql

# Install dependencies
python3 -m venv .venv
. ./.venv/bin/activate
pip install -e .
