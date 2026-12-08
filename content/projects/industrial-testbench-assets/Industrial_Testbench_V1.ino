#include <Arduino.h>
#include <Wire.h>
#include <WiFi.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <ModbusIP_ESP8266.h>

// =========================================
// PROJECT: Industrial Testbench V1.0
// REVISION: 0.5
// AUTHOR: Kunal Bhai Patel
// =========================================

// WIFI CONFIGURATION
#include "secrets.h"

// OLED CONFIGURATION
#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
#define OLED_ADDRESS 0x3C

Adafruit_SSD1306 display(
  SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, -1
);

// MODBUS CONFIGURATION
ModbusIP mb;

const uint16_t REG_SETPOINT = 0;
const uint16_t REG_TEMPERATURE = 0;
const uint16_t MODBUS_PORT = 502;

const float SCALE = 10.0;

// PROCESS VARIABLES
float setpoint = 40.0;
float temperature = 22.0;
float error = 0.0;

// SYSTEM STATUS
bool oledReady = false;
bool modbusStarted = false;

// TIMING CONFIGURATION
unsigned long previousMillis = 0;
const unsigned long interval = 1000;

// =========================================
// OLED DISPLAY
// =========================================

void updateDisplay() {

  if (!oledReady) return;

  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);

  display.setCursor(0, 0);
  display.println("TESTBENCH V1.0");

  display.drawLine(
    0, 10, 127, 10, SSD1306_WHITE
  );

  display.setCursor(0, 15);
  display.print("SP:   ");
  display.print(setpoint, 1);
  display.println(" C");

  display.setCursor(0, 25);
  display.print("PV:   ");
  display.print(temperature, 1);
  display.println(" C");

  display.setCursor(0, 35);
  display.print("ERR:  ");
  display.print(error, 1);
  display.println(" C");

  display.drawLine(
    0, 44, 127, 44, SSD1306_WHITE
  );

  display.setCursor(0, 47);

  if (WiFi.status() == WL_CONNECTED) {

    display.println("MODBUS | ONLINE");

    display.setCursor(0, 56);
    display.print("IP:");
    display.print(WiFi.localIP());

  } else {

    display.println("WIFI OFFLINE");
  }

  display.display();
}

// =========================================
// MODBUS SERVER INITIALIZATION
// =========================================

void startModbusServer() {

  mb.server(MODBUS_PORT);

  // Read/write setpoint register
  mb.addHreg(
    REG_SETPOINT,
    (uint16_t)(setpoint * SCALE)
  );

  // Read-only temperature register
  mb.addIreg(
    REG_TEMPERATURE,
    (uint16_t)(temperature * SCALE)
  );

  modbusStarted = true;

  Serial.println("Modbus TCP server started");
  Serial.print("IP address: ");
  Serial.println(WiFi.localIP());
  Serial.println("TCP Port: 502");
}

// THERMAL MODEL PARAMETERS
const float ambientTemp = 22.0;
const float thermalTau = 20.0;
const float plantGain = 0.6;

// PI CONTROLLER PARAMETERS
const float Kp = 3.0;
const float Ki = 0.15;

float integral = 0.0;
float heaterOutput = 0.0;

// CONTROL TIMING
unsigned long lastControlMillis = 0;
const unsigned long controlInterval = 100;



void updateControl(float dt) {

  // Calculate control error
  error = setpoint - temperature;

  // Proportional term
  float proportional = Kp * error;

  // Proposed integral term
  float candidate = integral + Ki * error * dt;

  float unsaturated = proportional + candidate;

  // Anti-windup protection
  if ((unsaturated >= 0.0 && unsaturated <= 100.0) ||
      (unsaturated > 100.0 && error < 0.0) ||
      (unsaturated < 0.0 && error > 0.0)) {

    integral = candidate;
  }

  // Limit heating power to 0-100%
  heaterOutput = constrain(
    proportional + integral,
    0.0f,
    100.0f
  );

  // First-order thermal plant model
  float dTdt = (
    ambientTemp
    + plantGain * heaterOutput
    - temperature
  ) / thermalTau;

  // Numerical integration: Euler method
  temperature = temperature + dTdt * dt;

  // Update error after simulation step
  error = setpoint - temperature;
}


// =========================================
// SYSTEM INITIALIZATION
// =========================================

void setup() {

  Serial.begin(115200);

  // Initialize I2C and OLED
  Wire.begin(21, 22);

  Wire.beginTransmission(OLED_ADDRESS);

  if (Wire.endTransmission() == 0) {

    oledReady = display.begin(
      SSD1306_SWITCHCAPVCC,
      OLED_ADDRESS
    );
  }

  // Initialize Wi-Fi
  WiFi.mode(WIFI_STA);
  WiFi.setAutoReconnect(true);
  WiFi.begin(ssid, password);

  Serial.println("========================");
  Serial.println("INDUSTRIAL TESTBENCH V1.0");
  Serial.println("Firmware Revision: 0.5");
  Serial.println("Connecting to Wi-Fi...");
  Serial.println("========================");
  lastControlMillis = millis();
}

// =========================================
// MAIN PROGRAM
// =========================================


void loop() {

  // ===================================
  // MODBUS COMMUNICATION
  // ===================================

  if (WiFi.status() == WL_CONNECTED) {

    if (!modbusStarted) {
      startModbusServer();
    }

    mb.task();

    // Receive remote setpoint
    setpoint = mb.Hreg(REG_SETPOINT) / SCALE;

    // Validate setpoint
    setpoint = constrain(setpoint, 22.0f, 75.0f);

    // Keep register consistent with valid setpoint
    mb.Hreg(
      REG_SETPOINT,
      (uint16_t)roundf(setpoint * SCALE)
    );
  }

  unsigned long currentMillis = millis();

  // ===================================
  // PI CONTROLLER AND THERMAL MODEL
  // ===================================

  if (currentMillis - lastControlMillis
      >= controlInterval) {

    float dt =
      (currentMillis - lastControlMillis) / 1000.0f;

    lastControlMillis = currentMillis;

    // Execute control algorithm
    updateControl(dt);

    // Publish updated process temperature
    if (modbusStarted) {

      mb.Ireg(
        REG_TEMPERATURE,
        (uint16_t)roundf(temperature * SCALE)
      );
    }
  }

  // ===================================
  // SERIAL MONITOR AND OLED
  // ===================================

  if (currentMillis - previousMillis >= interval) {

    previousMillis = currentMillis;

    Serial.print("SP: ");
    Serial.print(setpoint, 1);

    Serial.print(" | PV: ");
    Serial.print(temperature, 1);

    Serial.print(" | ERR: ");
    Serial.print(error, 1);

    Serial.print(" | Heater: ");
    Serial.print(heaterOutput, 1);
    Serial.print("%");

    Serial.print(" | Modbus: ");

    if (modbusStarted &&
        WiFi.status() == WL_CONNECTED) {

      Serial.print("ONLINE | IP: ");
      Serial.println(WiFi.localIP());

    } else {

      Serial.println("OFFLINE");
    }

    updateDisplay();
  }

  delay(1);
}
