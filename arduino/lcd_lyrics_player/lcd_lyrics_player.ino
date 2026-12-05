#include <LiquidCrystal.h>

// LCD connections: RS, E, D4, D5, D6, D7
LiquidCrystal lcd(12, 11, 5, 4, 3, 2);

String receivedText = "";

void setup() {
    Serial.begin(9600);

    lcd.begin(16, 2);
    lcd.clear();

    lcd.setCursor(0, 0);
    lcd.print("Lyrics Player");

    lcd.setCursor(0, 1);
    lcd.print("Waiting...");
}

void loop() {
    while (Serial.available()) {
        char c = Serial.read();

        if (c == '\n') {
            displayLyrics(receivedText);
            receivedText = "";
        }
        else if (c != '\r' && receivedText.length() < 64) {
            receivedText += c;
        }
    }
}

void displayLyrics(String message) {
    int separator = message.indexOf('|');

    if (separator == -1) {
        return;
    }

    String line1 = message.substring(0, separator);
    String line2 = message.substring(separator + 1);

    line1 = line1.substring(0, 16);
    line2 = line2.substring(0, 16);

    while (line1.length() < 16) {
        line1 += ' ';
    }

    while (line2.length() < 16) {
        line2 += ' ';
    }

    lcd.setCursor(0, 0);
    lcd.print(line1);

    lcd.setCursor(0, 1);
    lcd.print(line2);
}
