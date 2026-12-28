#include <OneWire.h>
#include <DallasTemperature.h>

#define SENSOR_PIN 2
#define FAN_PIN 8

OneWire oneWire(SENSOR_PIN);
DallasTemperature sensors(&oneWire);

float T;
unsigned long startTime;

// Read temperature
float readTemperature() {
  sensors.requestTemperatures();
  float temp = sensors.getTempCByIndex(0);

  // Stop safely if sensor fails
  if (temp == DEVICE_DISCONNECTED_C ||
      temp < -55 || temp > 125) {

    digitalWrite(FAN_PIN, HIGH);
    Serial.println("Sensor error!");

    while (true) {
      delay(1000);
    }
  }

  return temp;
}

void setup() {

  digitalWrite(FAN_PIN, HIGH);
  pinMode(FAN_PIN, OUTPUT);

  Serial.begin(9600);
  sensors.begin();

  Serial.println("Heat liquid to 75 C");
}

void loop() {

  // STAGE 1: Wait until heated

  T = readTemperature();

  while (T < 74.5) {

    Serial.print("Heating: ");
    Serial.println(T, 2);

    delay(250);
    T = readTemperature();
  }

  Serial.println("Ready for cooling");

  // Wait until temperature reaches 70 C

  while (T > 70.0) {

    Serial.print("Waiting: ");
    Serial.println(T, 2);

    delay(250);
    T = readTemperature();
  }

  // STAGE 2: Switch ON fan FIRST

  digitalWrite(FAN_PIN, LOW);

  startTime = millis();

  Serial.println("Fan ON");
  Serial.print("D8 state: ");
  Serial.println(digitalRead(FAN_PIN));

  Serial.println("Time_s,Temperature_C");

  // Start data acquisition

  while (true) {

    unsigned long sampleTime = millis();

    // Switch OFF fan immediately at 40 C
    if (T <= 40.0) {
      digitalWrite(FAN_PIN, HIGH);
    }

    float time = (sampleTime - startTime) / 1000.0;

    Serial.print(time, 2);
    Serial.print(",");
    Serial.println(T, 2);

    if (T <= 40.0) {
      break;
    }

    // Maintain approximately 1 second interval
    while (millis() - sampleTime < 250) {
      delay(1);
    }

    T = readTemperature();
  }

  // STAGE 3: Finish experiment

  digitalWrite(FAN_PIN, HIGH);

  Serial.println("Fan OFF");
  Serial.println("Experiment completed");

  // Stop until Arduino is reset
  while (true) {
    delay(1000);
  }
}
