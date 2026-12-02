# https://www.geeksforgeeks.org/devops/create-docker-image/

# Use an existing base image
FROM docker.io/ubuntu:latest

# Set the working directory in the container
WORKDIR /app

# Copy application files from host to container
#COPY docker/sniff/scrape.py .
#COPY docker/sniff/requirements.txt .
COPY scrape.py .
COPY requirements.txt .

# Install dependencies
RUN apt-get upgrade && apt-get update && apt-get install -y \
    python3 \
    python3-pip \
	python3-venv \
	mariadb-server \
	mariadb-client \
	libmariadb3 \
	libmariadb-dev

RUN python3 -m venv --copies /app/.venv
RUN setcap 'cap_net_raw=eip' .venv/bin/python
RUN .venv/bin/pip install -r requirements.txt

# Set the default command to execute when the container starts
CMD [ "/app/.venv/bin/python", "/app/scrape.py" ]
