sudo curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo apt-get install screen
sudo mkdir app
sudo curl -fsSL https://raw.githubusercontent.com/JakobGSvendsen/MonitorADS1115/master/config_example.json -o ~/app/config.json
sudo curl -fsSL https://raw.githubusercontent.com/JakobGSvendsen/MonitorADS1115/master/init.sh -o ~/app/init.sh
sudo chmod 777  ~/app/init.sh
sudo curl -fsSL https://raw.githubusercontent.com/JakobGSvendsen/MonitorADS1115/master/rc.local -o /etc/rc.local