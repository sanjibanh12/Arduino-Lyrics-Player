
import serial
import time

# Change this to your Arduino's detected port
PORT = "/dev/ttyACM0"

arduino = serial.Serial(PORT, 9600, timeout=2)

# Arduino resets when serial connection opens
time.sleep(2)

arduino.reset_input_buffer()

print("Connected to Arduino!")

arduino.write(b"Hello from Python!\n")

response = arduino.readline().decode(
    "utf-8", errors="replace"
).strip()

print("Arduino response:", response)

arduino.close()

