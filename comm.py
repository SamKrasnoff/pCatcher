"""Arduino serial bridge and GPS parser for future website forwarding.

This script reads lines from the Arduino over serial, prints them to the console,
and runs a background thread to poll a GPS receiver for NMEA coordinates.
"""

import serial
import time
import sys
from datetime import datetime, timezone
import pytz
import threading

# Update these ports to match your connected devices.
ARDUINO_PORT = '/dev/ttyACM0'
ARDUINO_BAUD = 9600
GPS_PORT = '/dev/ttyACM1'
GPS_BAUD = 9600
LOCAL_TIMEZONE = 'America/New_York'

local_time = None


def init_serial(port, baud, timeout=1):
    """Open a serial connection and give the device time to reset."""
    ser = serial.Serial(port, baud, timeout=timeout)
    time.sleep(2)
    return ser


def send_payload_to_website(payload):
    """Placeholder for sending structured payloads to a web service."""
    print('Prepared payload for website:', payload)


def parse_nmea_time(nmea_time, nmea_date):
    """Convert NMEA UTC time and date into a local timestamp string."""
    hh = int(nmea_time[:2])
    mm = int(nmea_time[2:4])
    ss = float(nmea_time[4:])

    dd = int(nmea_date[:2])
    mm_ = int(nmea_date[2:4])
    yy = int(nmea_date[4:]) + 2000

    utc_dt = datetime(yy, mm_, dd, hh, mm, int(ss), int((ss % 1) * 1e6), tzinfo=timezone.utc)
    local_dt = utc_dt.astimezone(pytz.timezone(LOCAL_TIMEZONE))
    return local_dt.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]


def poll_gps(port=GPS_PORT, baud=GPS_BAUD):
    """Continuously read GPS NMEA data and build timestamped payloads."""
    gps_serial = serial.Serial(port, baud, timeout=5)

    # Request the GPS module to output the most common NMEA sentences.
    gps_serial.write(b'$PMTK314,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0*28\r\n')

    global local_time
    local_time = None

    try:
        while True:
            line = gps_serial.readline().decode('ascii', errors='replace').strip()
            if not line:
                continue

            if line.startswith('$GPRMC'):
                parts = line.split(',')
                if len(parts) > 9 and parts[2] == 'A':
                    local_time = parse_nmea_time(parts[1], parts[9])
                else:
                    print('No GPS fix yet...')

            if line.startswith('$GPGGA'):
                parts = line.split(',')
                if len(parts) >= 7 and parts[2] and parts[4]:
                    try:
                        lat = float(parts[2][:2]) + float(parts[2][2:]) / 60
                        if parts[3] == 'S':
                            lat = -lat

                        lon = float(parts[4][:3]) + float(parts[4][3:]) / 60
                        if parts[5] == 'W':
                            lon = -lon

                        payload = {
                            'type': 'gps',
                            'timestamp': local_time,
                            'latitude': lat,
                            'longitude': lon,
                        }

                        print(f'Timestamp: {local_time}, Latitude: {lat}, Longitude: {lon}')
                        print(payload)
                        send_payload_to_website(payload)

                        gps_serial.reset_output_buffer()
                        time.sleep(2)
                    except ValueError:
                        print('Waiting for valid GPS coordinates...')
    except KeyboardInterrupt:
        print('GPS polling interrupted. Exiting...')
        sys.exit(0)


def main():
    """Start the GPS thread and process incoming Arduino lines."""
    arduino_serial = init_serial(ARDUINO_PORT, ARDUINO_BAUD)

    gps_thread = threading.Thread(target=poll_gps, daemon=True)
    gps_thread.start()

    try:
        while True:
            if arduino_serial.in_waiting > 0:
                line = arduino_serial.readline().decode('utf-8', errors='replace').rstrip()
                print(f'Received: {line}')
    except KeyboardInterrupt:
        print('Serial monitor interrupted. Closing connection.')
        arduino_serial.close()
        sys.exit(0)


if __name__ == '__main__':
    main()
