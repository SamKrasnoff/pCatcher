#include <Wire.h>
#include <Adafruit_Sensor.h>
#include <Adafruit_BNO055.h>
#include <utility/imumaths.h>
#include <Arduino.h>
#include "Adafruit_SHT31.h"

// Create the SHT31 temperature/humidity sensor object.
Adafruit_SHT31 sht31 = Adafruit_SHT31();

// Delay between loop iterations, in milliseconds.
#define BNO055_SAMPLERATE_DELAY_MS (2000)

// BNO055 I2C address: 0x28 is common, 0x29 is alternate.
Adafruit_BNO055 bno = Adafruit_BNO055(55, 0x28);

void setup(void)
{
  // Initialize serial communication for monitoring output.
  Serial.begin(115200);

  // Wait for the serial connection to be ready.
  while (!Serial) delay(10);

  // Initialize the SHT31 sensor over I2C.
  if (!sht31.begin(0x44)) {
    Serial.println("Couldn't find SHT31");
    while (1) delay(1);
  }

  Serial.println("Orientation Sensor Raw Data Test");
  Serial.println("");

  // Initialize the BNO055 IMU sensor.
  if (!bno.begin()) {
    Serial.println("Ooops, no BNO055 detected ... Check your wiring or I2C ADDR!");
    while (1);
  }

  delay(1000);

  // Print the internal temperature from the BNO055 as a startup check.
  int8_t temp = bno.getTemp();
  Serial.print("Current Temperature: ");
  Serial.print(temp);
  Serial.println(" C");
  Serial.println("");

  // Use the external crystal oscillator if available for better accuracy.
  bno.setExtCrystalUse(true);

  Serial.println("Calibration status values: 0=uncalibrated, 3=fully calibrated");
}

void loop(void)
{
  // Read quaternion orientation from the BNO055.
  imu::Quaternion quat = bno.getQuat();

  float qw = quat.w();
  float qx = quat.x();
  float qy = quat.y();
  float qz = quat.z();

  // Convert quaternion to roll, pitch, and yaw in degrees.
  float roll = atan2(2.0 * (qw * qx + qy * qz), 1 - 2.0 * (qx * qx + qy * qy)) * 180.0 / PI;
  float pitch = asin(2.0 * (qw * qy - qz * qx)) * 180.0 / PI;
  float yaw = atan2(2.0 * (qw * qz + qx * qy), 1 - 2.0 * (qy * qy + qz * qz)) * 180.0 / PI;

  if (yaw < 0) {
    yaw += 360.0; // Normalize yaw to the 0-360 range.
  }

  Serial.print("Roll: ");
  Serial.print(roll);
  Serial.print(" Pitch: ");
  Serial.print(pitch);
  Serial.print(" Yaw: ");
  Serial.print(yaw);
  Serial.print("\t\t");

  // Read temperature and humidity from the SHT31.
  float temperature = sht31.readTemperature();
  float humidity = sht31.readHumidity();

  if (!isnan(temperature)) {
    Serial.print("Temp *C = ");
    Serial.print(temperature);
    Serial.print("\t\t");
  } else {
    Serial.println("Failed to read temperature");
  }

  if (!isnan(humidity)) {
    Serial.print("Hum. % = ");
    Serial.println(humidity);
  } else {
    Serial.println("Failed to read humidity");
  }

  // Wait before taking the next sample.
  delay(BNO055_SAMPLERATE_DELAY_MS);
}
