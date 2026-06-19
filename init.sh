#!/bin/sh -e
# 1. Build the container image locally on your Pi
docker build -t ntc-monitor https://raw.githubusercontent.com/JakobGSvendsen/MonitorADS1115/master/Dockerfile
#docker build --tag monitor https://raw.githubusercontent.com/JakobGSvendsen/MonitorADS1115/master/Dockerfile
#docker run --hostname $(hostname) --interactive --rm --tty --privileged -v /home/mindfields/config.json:/root/ntc-monitor/config.json ntc-monitor
# 2. Run the container with hardware I2C device mappings exposed
docker run \
  --hostname $(hostname) \
  --interactive \
  --rm \
  --tty \
  --privileged \
  -v  ~/app/config.json:/root/ntc-monitor/config.json \
  ntc-monitor

