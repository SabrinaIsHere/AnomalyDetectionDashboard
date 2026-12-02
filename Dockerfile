# https://www.geeksforgeeks.org/devops/create-docker-image/
# Web app, has to be here or it can't see the code

# Use an existing base image
FROM docker.io/ubuntu:latest

# Set the working directory in the container
WORKDIR /app

# Copy application files from host to container
COPY . .
RUN rm -rf .venv

# Install dependencies
RUN apt-get upgrade && apt-get update && apt-get install -y \
    python3 \
    python3-pip \
	python3-venv \
	mariadb-server \
	mariadb-client \
	libmariadb3 \
	libmariadb-dev \
	git 

#RUN git clone https://github.com/SabrinaIsHere/AnomolyDetectionDashboard
#WORKDIR /app/AnomolyDetectionDashboard

# Main setup stuff
#RUN chmod +x setup.sh
#RUN ./setup.sh

# Start database
#nohup sh -c mariadbd-safe
#RUN systemctl enable mariadb
#RUN systemctl start mariadb
#RUN mariadb -u root -p -e "create database anomaly_detector;"
#RUN mariadb -u root -p -e "create user ad@localhost identified by 'ad';"
#RUN mariadb -u root -p -e "grant all privileges on anomaly_detector.* to 'ad'@'localhost'"
#RUN mariadb -u ad -pad anomaly_detector < anomaly_detector/schema.sql
RUN python3 -m venv --copies /app/.venv
RUN setcap 'cap_net_raw=eip' .venv/bin/python
#RUN . ./.venv/bin/activate
RUN .venv/bin/pip install -e .
RUN setcap 'cap_net_raw=eip' .venv/bin/flask

EXPOSE 5000

# Set the default command to execute when the container starts
#CMD ["/app/.venv/bin/flask", "--app", "anomaly_detector", "run", "--host=0.0.0.0", "--port=5000"]
CMD [ "/app/.venv/bin/gunicorn", "-w", "4", "--bind", "0.0.0.0:5000", "anomaly_detector:create_app()" ]
