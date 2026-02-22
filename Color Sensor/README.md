# TCS3200 Color Sensor Setup

This project allows you to read RGB color values from a TCS3200 color sensor using a Raspberry Pi Zero W.

## Installation

1. **Connect via SSH**:
   ```bash
   ssh rpizero
   ```

2. **Enable I2C/GPIO** (if not already enabled):
   ```bash
   sudo raspi-config
   # Navigate to: Interface Options → Enable I2C (optional)
   # GPIO should be enabled by default
   ```

3. **Install required Python packages**:
   ```bash
   sudo apt update
   sudo apt install python3-rpi.gpio -y
   ```

4. **Upload the code** to your Pi:
   ```bash
   # From your local machine, copy files to the Pi
   scp color_sensor.py rpizero:~/
   ```

## Wiring

See [WIRING.md](WIRING.md) for detailed connection instructions.

**Quick reference**:
- VCC → 3.3V (Pin 1)
- GND → GND (Pin 6)
- OE → GPIO 4 (Pin 7) - for power control
- S0 → GPIO 17 (Pin 11)
- S1 → GPIO 27 (Pin 13)
- S2 → GPIO 22 (Pin 15)
- S3 → GPIO 23 (Pin 16)
- OUT → GPIO 24 (Pin 18)

## Usage

Run the color sensor reader:

```bash
python3 color_sensor.py
```

The script will continuously read and display:
- Raw frequency values for R, G, B
- Normalized RGB values (0-255)
- Hexadecimal color code

Press `Ctrl+C` to exit.

## Calibration Tips

1. **White Balance**: Point the sensor at a white surface and note the RGB values. You can adjust the normalization function if needed.

2. **Lighting**: For best results, use the sensor in consistent lighting conditions or rely on the onboard LED.

3. **Distance**: Keep the sensor 2-10mm from the surface being measured.

## Troubleshooting

- **No readings / all zeros**: Check your wiring, especially the OUT pin connection
- **Erratic readings**: Ensure stable power supply (3.3V) and good connections
- **Permission denied**: Run with `sudo python3 color_sensor.py`
- **GPIO warnings**: The script disables warnings, but you can enable them by removing `GPIO.setwarnings(False)`

## Advanced Features

### Power Control

The sensor can be turned on/off programmatically to save power. In your own scripts:

```python
import sys
sys.path.append('/home/pi')
from color_sensor import setup, enable_sensor, disable_sensor, read_color

setup()

# Turn sensor off when not in use
disable_sensor()

# Turn on only when reading
enable_sensor()
r, g, b = read_color()
disable_sensor()
```

## Example Output

```
Reading color sensor...
Press Ctrl+C to exit

Raw Frequencies - R: 45.2 Hz, G: 89.3 Hz, B: 123.7 Hz
RGB Values      - R: 178, G: 78, B: 12
Hex Color: #B24E0C
--------------------------------------------------
```
