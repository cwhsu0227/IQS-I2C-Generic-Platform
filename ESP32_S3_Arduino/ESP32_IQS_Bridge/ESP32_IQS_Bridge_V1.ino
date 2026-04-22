#include <Wire.h>

// 腳位定義
#define SDA_PIN 8
#define SCL_PIN 9
#define RDY_PIN 10  // 連接到 IQS327 的 RDY 腳位 [cite: 101]
#define I2C_FREQ 400000 

bool useRdyMode = false; // 預設為 IQS391 模式 (Standard)

void setup() {
  Serial.begin(115200);
  Wire.begin(SDA_PIN, SCL_PIN, I2C_FREQ);
  pinMode(RDY_PIN, INPUT_PULLUP); // RDY 外部需 PULL UP [cite: 507, 530]
  Serial.println("ESP32-S3 Universal IQS Bridge Ready");
}

void loop() {
  if (Serial.available() > 0) {
    String cmdStr = Serial.readStringUntil('\n');
    cmdStr.trim();
    if (cmdStr.length() > 0) processCommand(cmdStr);
  }
}

// 針對 IQS327 的強制通訊邏輯 [cite: 585, 593-600]
bool ensureI2CWindow(uint8_t devAddr) {
  if (!useRdyMode) return true; // IQS391 不需要 RDY
  
  if (digitalRead(RDY_PIN) == LOW) return true; // RDY 已是 LOW 代表視窗已開啟 [cite: 538, 542]

  // 發送 Force Communication 指令: 寫入 0xFF [cite: 593, 597]
  Wire.beginTransmission(devAddr);
  Wire.write(0xFF);
  Wire.endTransmission();

  unsigned long start = millis();
  while (digitalRead(RDY_PIN) == HIGH) {
    if (millis() - start > 60) return false; // 逾時 (規格書最大等待約 45ms) [cite: 592]
  }
  return true;
}

void processCommand(String cmdStr) {
  char cmdType = cmdStr.charAt(0);
  int firstComma = cmdStr.indexOf(',');
  
  if (cmdType == 'M') {
    useRdyMode = (cmdStr.substring(firstComma + 1).toInt() == 1);
    Serial.print("OK,Mode:");
    Serial.println(useRdyMode ? "IQS327" : "IQS391");
    return;
  }

  int secondComma = cmdStr.indexOf(',', firstComma + 1);
  int thirdComma = cmdStr.indexOf(',', secondComma + 1);
  uint8_t devAddr = strtol(cmdStr.substring(firstComma + 1, secondComma).c_str(), NULL, 16);

  if (cmdType == 'R') {
    uint16_t regAddr = strtol(cmdStr.substring(secondComma + 1).c_str(), NULL, 16);
    if (ensureI2CWindow(devAddr)) readI2C(devAddr, regAddr);
    else Serial.println("ERR,RDY Timeout");
  } 
  else if (cmdType == 'W') {
    uint16_t regAddr = strtol(cmdStr.substring(secondComma + 1, thirdComma).c_str(), NULL, 16);
    uint16_t data = strtol(cmdStr.substring(thirdComma + 1).c_str(), NULL, 16);
    if (ensureI2CWindow(devAddr)) writeI2C(devAddr, regAddr, data);
    else Serial.println("ERR,RDY Timeout");
  }
}

void writeI2C(uint8_t devAddr, uint16_t regAddr, uint16_t data) {
  Wire.beginTransmission(devAddr);
  if (useRdyMode) {
    Wire.write((uint8_t)(regAddr & 0xFF)); // IQS327: 8-bit Addr [cite: 512, 523]
    Wire.write((uint8_t)(data & 0xFF));    // 16-bit Data Little-Endian [cite: 523, 525]
    Wire.write((uint8_t)(data >> 8));
  } else {
    Wire.write((uint8_t)(regAddr & 0xFF)); // IQS391: 16-bit Addr LSB
    Wire.write((uint8_t)(regAddr >> 8));   // IQS391: 16-bit Addr MSB
    Wire.write((uint8_t)(data & 0xFF));    // 8-bit Data
  }
  if (Wire.endTransmission() == 0) Serial.println("OK,Write Success");
  else Serial.println("ERR,I2C Fail");
}

void readI2C(uint8_t devAddr, uint16_t regAddr) {
  Wire.beginTransmission(devAddr);
  Wire.write((uint8_t)(regAddr & 0xFF));
  if (!useRdyMode) Wire.write((uint8_t)(regAddr >> 8));
  
  if (Wire.endTransmission(false) != 0) { Serial.println("ERR,Addr NACK"); return; }

  int bytesToRead = useRdyMode ? 2 : 1; // IQS327 讀 16-bit [cite: 523]
  Wire.requestFrom((uint16_t)devAddr, (uint8_t)bytesToRead, true);
  
  if (Wire.available() == bytesToRead) {
    uint16_t res = Wire.read();
    if (useRdyMode) res |= (Wire.read() << 8); // Little-Endian 組裝 [cite: 525]
    Serial.print("OK,0x");
    if (res < 0x10) Serial.print("0");
    if (useRdyMode && res < 0x1000) Serial.print("0");
    Serial.println(res, HEX);
  } else Serial.println("ERR,Read Fail");
}