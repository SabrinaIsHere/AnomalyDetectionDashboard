systemctl enable mariadb
systemctl start mariadb
sudo mariadb -u root -p -e "create database anomaly_detector;"
sudo mariadb -u root -p -e "create user ad@localhost identified by 'ad';"
sudo mariadb -u root -p -e "grant all privileges on anomaly_detector.* to 'ad'@'localhost'"
sudo mariadb -u ad -pad anomaly_detector < anomaly_detector/schema.sql
