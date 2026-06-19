# MonitorADS1115 Greenhouse Telemetry

This project runs a high-precision Python 3 telemetry service on a Raspberry Pi 2. It tracks environmental temperatures using an environmental 10k NTC thermistor wired into a low-side voltage divider circuit via the **HW-660 ADS1115 ADC HAT**, pushing live telemetry metrics securely to an Azure Functions backend.

---

## 🛠️ Hardware Requirements & Wiring

### Parts
* **Microcontroller:** Raspberry Pi 2 (or newer 40-pin model)
* **ADC HAT:** HW-660 4-Input ADS1115 Breakout Module
* **Sensor:** External NTC R25C 10K (Beta 3950 Curve) Thermistor
* **Fixed Resistor:** 10kΩ Resistor (1% tolerance preferred)

### 1. Conceptual Circuit Diagram
The ADC pin (A1) connects directly to the junction between the 10k resistor and the NTC thermistor to read the fluctuating analog voltage scale.

```text
       [ Raspberry Pi 3.3V Power Pin ]
                     │
                     ▼
           ┌───────────────────┐
           │ 10kΩ Fixed        │
           │ Resistor          │
           └───────────────────┘
                     │
                     ├───► [ Connects to HW-660 Pin A1 ]
                     │
           ┌───────────────────┐
           │ External 10kΩ     │
           │ NTC Thermistor    │
           └───────────────────┘
                     │
                     ▼
         [ Raspberry Pi Ground Pin (GND) ]
```

### 2. Physical Breadboard Connection Layout
Arrange your hardware leads on the prototyping breadboard using an open terminal row to act as your shared signal bridge.

```text
  HW-660 HAT TERMINALS                    BREADBOARD ROWS
 ┌──────────────────────┐               ┌─────────────────────────────────┐
 │                      │               │   (Power Input Row)             │
 │         VDD / 3.3V  ─┼──────────────►│ [■]──┐                          │
 │                      │               ├──────┼──────────────────────────┤
 │         GND          ─┼──────┐       │   (Shared Junction Row)         │
 │                      │      │       │   ┌──[■]◄─── [ 10k Fixed Resistor ]
 │         A1           ─┼──┐   │       │   │                             │
 │                      │  │   │       │   └──[■]◄─── [ 10k NTC Sensor ] │
 └──────────────────────┘  │   │       ├──────┼──────────────────────────┤
                           │   │       │   (Ground Return Row)            │
                           └───┼──────►│ [■]──┘                          │
                               │        └─────────────────────────────────┘
                               └───────► (Connects to GND Rail)
```

### 📋 Wiring Step Instructions:
1. Run a wire from the HAT's **VDD / 3.3V** pin to an empty row column line on your breadboard. Place one leg of your **10k Fixed Resistor** into that same power row.
2. Route the second leg of the **10k Fixed Resistor** into a completely separate empty row on the breadboard. This row acts as your **Shared Junction**.
3. Place one leg of your **External 10k NTC Thermistor** into that same **Shared Junction** row so it makes electrical contact with the fixed resistor leg.
4. Run a dedicated data feedback jumper wire from that **Shared Junction** row straight into the **A1 input terminal screw** on the HW-660 HAT.
5. Place the remaining loose leg of the **External 10k NTC Thermistor** into an open row, and run a wire from that terminal row directly back to the **GND terminal** on your HAT.

---

## 💾 Host OS Preparation

### 1. Enable Raspberry Pi I2C Bus
The Pi's hardware communication bus must be enabled to communicate with the HAT.
1. Run `sudo raspi-config` in your terminal.
2. Navigate to **Interface Options** ➡️ **I2C**.
3. Select **<Yes>** to enable the ARM I2C interface.
4. Exit the menu and restart your system with `sudo reboot`.

### 2. Verify Hardware Detection
Install I2C diagnostics utilities to verify the HAT is communicating on address `0x48`:
```bash
sudo apt-get update && sudo apt-get install -y i2c-tools
sudo i2cdetect -y 1
```

### 3. Install Docker Engine
Install the modern Docker runtime engine on your Raspberry Pi:
```bash
sudo curl -fsSL https://docker.com -o get-docker.sh
sudo sh get-docker.sh
```

---

## ⚙️ Local Configuration Setup

To keep production secrets out of source control repositories, configuration files are isolated on the local file system.

1. Create a home base directory for your configurations:
   ```bash
   mkdir -p /home/mindfields
   ```
2. Create and edit your secret config file using `nano`:
   ```bash
   sudo nano /home/mindfields/config.json
   ```
3. Paste and update the template payload with your explicit Azure Function endpoint details:
   ```json
   {
       "SendUri": "https://azurewebsites.net",
       "SendApiKey": "your-azure-functions-x-key-token"
   }
   ```
4. Press `Ctrl+O` then `Enter` to save, and `Ctrl+X` to exit the text editor.

---

## 🐳 Containerized Deployment

This app container isolates Python dependencies (`requests`, `Adafruit-ADS1x15`) while running in a privileged space to talk directly to the hardware pins.

### 1. Build the Docker Image
Execute this command from the directory containing your `Dockerfile` and `ntc_monitor.py` script:
```bash
docker build -t ntc-monitor .
```

### 2. Run the Container
Launch the data engine using the tracking configurations, mapping the local file variables directly over the processing application layer:

```bash
docker run \
  --hostname \$(hostname) \
  --interactive \
  --rm \
  --tty \
  --privileged \
  -v /home/mindfields/config.json:/root/ntc-monitor/config.json \
  ntc-monitor
```

### 💡 Runtime Flags Breakdown
* `--privileged`: Temporarily overrides sandboxing barriers, granting the container direct access to the Pi's `/dev/i2c-1` communication lanes.
* `-v /home/mindfields/...`: Binds your external local configuration file directly inside the runtime script folder.
* `--rm`: Auto-cleans the workspace cache cleanly upon terminal keyboard exit (`Ctrl+C`).
