# Arduino UNO + 16x2 LCD Wiring

This project uses a 16x2 LCD in 4-bit mode with the Arduino UNO.

## Connection Diagram

```mermaid
flowchart LR
    A[Arduino UNO] -->|D12| RS[LCD RS]
    A -->|D11| E[LCD E]
    A -->|D5| D4[LCD D4]
    A -->|D4| D5[LCD D5]
    A -->|D3| D6[LCD D6]
    A -->|D2| D7[LCD D7]
    A -->|5V| VDD[LCD VDD]
    A -->|GND| VSS[LCD VSS]
    A -->|GND| RW[LCD RW]
    A -->|5V| POT1[Potentiometer end]
    A -->|GND| POT2[Potentiometer end]
    POT3[Potentiometer wiper] --> V0[LCD V0]
    A -->|5V through resistor| LEDA[LCD LED+]
    A -->|GND| LEDK[LCD LED-]
```

## Complete Pin Mapping

| LCD Pin | Signal | Arduino / Connection |
|---|---|---|
| 1 | VSS | GND |
| 2 | VDD | 5V |
| 3 | V0 | Potentiometer wiper |
| 4 | RS | D12 |
| 5 | RW | GND |
| 6 | E | D11 |
| 11 | D4 | D5 |
| 12 | D5 | D4 |
| 13 | D6 | D3 |
| 14 | D7 | D2 |
| 15 | LED+ | 5V through suitable resistor |
| 16 | LED- | GND |

## Contrast Adjustment

Connect the two outer terminals of a 10k potentiometer to 5V and GND.
Connect its middle terminal to LCD pin V0.

Turn the potentiometer until the characters become clearly visible.

## Important Notes

- Connect Arduino GND and LCD GND together.
- Keep LCD RW connected to GND.
- Use a suitable current-limiting resistor for the backlight unless the LCD module already includes one.
- The LCD uses 4-bit communication.
- The Arduino firmware communicates with the Python application over USB serial at 9600 baud.

## Firmware

The corresponding Arduino sketch is:

`arduino/lcd_lyrics_player/lcd_lyrics_player.ino`
