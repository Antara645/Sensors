from machine import Pin, ADC, I2C
import dht
import time
from ssd1306 import SSD1306_I2C

# Pin Configuration
pulse_pin = ADC(Pin(34))  # Simulate Pulse Sensor with a potentiometer
pulse_pin.atten(ADC.ATTN_11DB)  # Full range: 0 - 3.3V

dht_sensor = dht.DHT22(Pin(15))  # DHT22 Sensor on GPIO 15
led = Pin(16, Pin.OUT)  # LED on GPIO 16
buzzer = Pin(13 , Pin.OUT)  # Buzzer on GPIO 17

# I2C OLED Configuration
i2c = I2C(0, scl=Pin(22), sda=Pin(21))  # GPIO 22 = SCL, GPIO 21 = SDA
oled = SSD1306_I2C(128, 64, i2c)  # 128x64 OLED display

# Thresholds
HEART_RATE_THRESHOLD = 100  # Beats per minute (bpm)
TEMP_THRESHOLD = 37.0       # Celsius

def get_heart_rate():
    """Simulate heart rate using a potentiometer."""
    pulse_value = pulse_pin.read()  # Read analog value (0-4095)
    heart_rate = int(60 + (pulse_value / 4095) * 60)  # Map to 60-120 bpm
    return heart_rate

def read_dht():
    """Read temperature and humidity from DHT22."""
    try:
        dht_sensor.measure()
        temp = dht_sensor.temperature()  # Temperature in Celsius
        hum = dht_sensor.humidity()      # Humidity in %
        return temp, hum
    except OSError as e:
        print("Error reading DHT22:", e)
        return None, None

def update_display(temp, hum, heart_rate):
    """Update the OLED display with current readings."""
    oled.fill(0)  # Clear the display
    oled.text("Health Monitor", 0, 0)
    oled.text(f"Temp: {temp:.1f}C", 0, 16)
    oled.text(f"Hum: {hum:.1f}%", 0, 32)
    oled.text(f"HR: {heart_rate} bpm", 0, 48)
    oled.show()

def main():
    while True:
        # Read sensors
        heart_rate = get_heart_rate()
        temp, hum = read_dht()

        if temp is not None and hum is not None:
            # Update OLED
            update_display(temp, hum, heart_rate)

            # LED Alert
            if heart_rate > HEART_RATE_THRESHOLD or temp > TEMP_THRESHOLD:
                led.on()  # Turn on LED if any parameter exceeds its threshold
            else:
                led.off()

            # Buzzer Alert: Both parameters exceed thresholds
            if heart_rate > HEART_RATE_THRESHOLD and temp > TEMP_THRESHOLD:
                buzzer.on()  # Activate the buzzer
            else:
                buzzer.off()  # Deactivate the buzzer

            # Debug prints
            print(f"Temperature: {temp}C, Humidity: {hum}%, Heart Rate: {heart_rate} bpm")
        else:
            print("Failed to read sensors.")

        time.sleep(2)  # Update every 2 seconds

# Run the main loop
main()
