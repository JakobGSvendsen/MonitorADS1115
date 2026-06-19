import os
import time
import math
import socket
import json
import requests
import Adafruit_ADS1x15

# Initialize the ADS1115 ADC
adc = Adafruit_ADS1x15.ADS1115()

# GAIN = 1 allows a full measurable range of +/- 4.096V
GAIN = 1

# Standard Voltage Divider Constants
Vin = 3.3          # Standard Raspberry Pi 3.3V power rail
Ro = 10000         # 10k fixed resistor

# Standard NTC 10K (Beta 3950 Curve) Constants
BETA = 3950       
T0 = 298.15        # 25 degrees Celsius in Kelvin (273.15 + 25)
R0 = 10000         # Base resistance of 10,000 Ohms at 25C

# Define configuration file path
CONFIG_FILE = "config.json"
VERBOSE = True  # Emulates PowerShell's $VerbosePreference

# --- 1. Load Configurations From Local JSON File ---
try:
    if not os.path.exists(CONFIG_FILE):
        raise FileNotFoundError(f"Configuration file '{CONFIG_FILE}' not found.")
        
    with open(CONFIG_FILE, "r") as file:
        config_data = json.load(file)
        
    # Extract keys safely
    Uri = config_data.get("SendUri")
    ApiKey = config_data.get("SendApiKey")
    
    if not Uri or not ApiKey:
        raise KeyError("Missing 'SendUri' or 'SendApiKey' inside the JSON file.")

except (FileNotFoundError, json.JSONDecodeError, KeyError) as err:
    print(f"FATAL CONFIG ERROR: {err}")
    exit(1)

# --- 2. Build Dynamic HTTP Headers ---
# This matches your PowerShell $Headers hash table structure perfectly
Headers = {
    "Content-Type": "application/json",
    "x-functions-key": ApiKey
}

print('Reading External NTC on Channel A1 and pushing to Azure API... Press Ctrl-C to quit.')
print('-' * 75)

while True:
    # 1. Read ONLY Channel 1 explicitly to avoid on-board sensor data leaks
    raw_adc = adc.read_adc(1, gain=GAIN)
    
    # 2. Convert the signed 16-bit raw data into actual voltage
    Vout = (raw_adc / 32767.0) * 4.096

    # 3. Standard Low-Side Resistance Calculation (NTC to GND)
    if (Vin - Vout) == 0: 
        Vout = Vin - 0.001
    Rt = (Vout * Ro) / (Vin - Vout)
    
    # 4. Standard Beta Parameter Temperature Equation
    try:
        inv_T = (1.0 / T0) + (1.0 / BETA) * math.log(Rt / R0)
        TempK = 1.0 / inv_T
        TempC = TempK - 273.15
    except ValueError:
        TempC = 0.0

    print(f"Resistance: {round(Rt, 0)} Ohms  |  Temperature: {round(TempC, 1)} C")

    # ==============================================================================
    # 1. Create the Custom Object Payload
    # ==============================================================================
    metric_object = {
        "Name": socket.gethostname(),  
        "Temperature_C": round(TempC, 1)
    }

    if VERBOSE:
        print(f"VERBOSE Sending Payload: {metric_object}")

    # ==============================================================================
    # 2. HTTP POST Request Block
    # ==============================================================================
    try:
        # Pushes your dictionary payload safely using your JSON config URI and headers
        response = requests.post(Uri, json=metric_object, headers=Headers, timeout=5)
        response.raise_for_status() 
        
        if VERBOSE:
            print(f"VERBOSE Request Success! Status Code: {response.status_code}")
        
    except requests.exceptions.RequestException as e:
        if VERBOSE:
            print(f"VERBOSE ERROR: {e}")

    # Wait 2 seconds to prevent component self-heating
    time.sleep(2)
