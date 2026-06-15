# pCatcher

pCatcher is a small data collection project that reads sensor values from an Arduino over I2C, parses GPS data in Python, and prepares the combined data for future delivery to a website.

## Project overview

- `pcatcherMain.ino` runs on an Arduino and reads from I2C sensors:
  - BNO055 orientation sensor
  - SHT31 temperature and humidity sensor
- `comm.py` runs on a host computer and reads serial data from the Arduino.
- A separate GPS module is polled by `comm.py` over a second serial port.
- Data can later be forwarded to a web service for display in a website.

## Hardware and software requirements

- Arduino board (Uno, Mega, or compatible)
- BNO055 IMU sensor
- SHT31 temperature/humidity sensor
- GPS module producing NMEA sentences over serial (optional but used in `comm.py`)
- I2C wiring for the sensors
- Python 3
- Python packages:
  - `pyserial`
  - `pytz`

Install Python dependencies:

```bash
python3 -m pip install pyserial pytz
```

## Arduino sketch: `pcatcherMain.ino`

The Arduino sketch initializes the BNO055 and SHT31 sensors, then enters a loop that:

1. Reads orientation quaternion data from the BNO055
2. Converts that quaternion to roll/pitch/yaw angles
3. Reads temperature and humidity from the SHT31
4. Prints human-readable values to the serial port

### Notes

- The sketch uses I2C and expects the BNO055 at address `0x28`.
- The SHT31 is initialized at address `0x44`.
- Output is printed on the Arduino serial port at `115200` baud.

## Python bridge: `comm.py`

The Python script opens a serial connection to the Arduino and prints each received line.
It also starts a background thread to poll a GPS receiver for NMEA GPS data.

### Configure serial ports

Edit the constants in `comm.py` to match your hardware:

- `ARDUINO_PORT` — your Arduino serial device (for Linux, often `/dev/ttyACM0` or `/dev/ttyUSB0`)
- `GPS_PORT` — your GPS receiver serial device (e.g. `/dev/ttyACM1`)

### How it works

- `comm.py` reads serial lines from the Arduino and echoes them.
- `poll_gps()` listens for `$GPRMC` and `$GPGGA` sentences, extracts UTC time and coordinates, and converts them to local time.
- A placeholder function is included for forwarding payloads to a website in the future.

## Running the project

1. Upload `pcatcherMain.ino` to your Arduino.
2. Connect the Arduino to your host computer.
3. Configure the serial ports in `comm.py`.
4. Run:

```bash
python3 comm.py
```

## Future website integration

The current code prints collected data to the console. The next step is to extend `comm.py` to send structured payloads to a web API or to a database for display in a website.

## Troubleshooting

- If the Arduino cannot connect, verify the correct serial device and baud rate.
- If `pytz` is missing, install it with `pip install pytz`.
- If GPS sentences are not appearing, verify the GPS module is connected and has a fix.
