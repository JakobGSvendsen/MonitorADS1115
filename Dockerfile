# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.

# Keep the base arm32v7 image for Raspberry Pi 2 compatibility
FROM arm32v7/ubuntu:bionic

# Prevent interactive prompts during apt package installation
ENV DEBIAN_FRONTEND=noninteractive

# 1. Install system utilities and Python 3 core runtimes
RUN apt-get update && apt-get install --no-install-recommends -y \
    ca-certificates \
    python3 \
    python3-pip \
    python3-setuptools \
    i2c-tools \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# 2. Set up the working application folder directory
WORKDIR /app

# 3. Install required Python package dependencies directly via pip3
# Note: Adafruit_ADS1x15 requires setuptools to install successfully
RUN pip3 install --no-cache-dir requests Adafruit-ADS1x15

# 4. Copy your local project files directly into the container
# This copies your python script and your config.json file
COPY . /app/

# 5. Execute your custom Python script as the primary application
ENTRYPOINT ["python3"]
CMD ["ntc_monitor.py"]
