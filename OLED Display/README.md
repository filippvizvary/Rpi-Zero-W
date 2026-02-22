# OLED Display Controller for Raspberry Pi Zero W

Python library and examples for controlling OLED displays using the luma.oled library on Raspberry Pi Zero W.

## Supported OLED Models

- **SSD1306** (128x64 or 128x32) - Most common, monochrome
- **SH1106** (128x64) - Newer variant, monochrome
- **SSD1331** (96x64) - Color OLED
- **SSD1351** (128x128) - Color OLED

## Features

- ✅ Support for multiple OLED display types
- ✅ Text rendering with custom fonts
- ✅ Graphics primitives (shapes, lines, etc.)
- ✅ Image display
- ✅ Animations and scrolling text
- ✅ Progress bars and data visualization
- ✅ Easy-to-use wrapper class

## Hardware Requirements

- Raspberry Pi Zero W
- OLED Display with I2C interface
- Jumper wires
- Power supply for Raspberry Pi

## Pin Configuration (Default I2C)

| OLED Pin | RPi Zero W Pin | GPIO Number | Description |
|----------|----------------|-------------|-------------|
| GND      | Pin 6 (GND)    | -           | Ground      |
| VCC      | Pin 1 (3.3V)   | -           | Power       |
| SDA      | Pin 3          | GPIO2       | I2C Data    |
| SCL      | Pin 5          | GPIO3       | I2C Clock   |

For custom GPIO27/GPIO17 setup, see LCD I2C documentation.

## Installation

### 1. Enable I2C Interface

```bash
sudo raspi-config
# Navigate to: Interface Options -> I2C -> Enable
```

### 2. Install System Dependencies

**IMPORTANT: Install these BEFORE installing Python packages!**

```bash
sudo apt-get update
sudo apt-get install -y i2c-tools python3-pip python3-dev 
sudo apt-get install -y libjpeg-dev zlib1g-dev libfreetype6-dev liblcms2-dev
```

### 3. Install Python Dependencies

**Option A: Using Virtual Environment (Recommended)**
```bash
# Create virtual environment
python3 -m venv ~/oled_env

# Activate virtual environment
source ~/oled_env/bin/activate

# Install packages
pip install luma.oled pillow
```

**Option B: System-wide Installation**
```bash
pip3 install luma.oled pillow --break-system-packages
```

### 4. Verify I2C Connection

```bash
# Install I2C tools if not already installed
sudo apt-get install -y i2c-tools

# Detect I2C devices
sudo i2cdetect -y 1
```

Common OLED I2C addresses:
- 0x3C (most common)
- 0x3D (alternative)

## Usage

### Simple Example

```python
from oled_display import SimpleOLED
import time

# Initialize OLED
oled = SimpleOLED(model='ssd1306', width=128, height=64, address=0x3C)

# Display text
oled.display_text("Hello, World!", "Raspberry Pi", "OLED Display")
time.sleep(3)

# Clear display
oled.clear()
```

### Using luma.oled Library Directly

```python
from luma.core.interface.serial import i2c
from luma.core.render import canvas
from luma.oled.device import ssd1306

# Initialize
serial = i2c(port=1, address=0x3C)
device = ssd1306(serial, width=128, height=64)

# Draw text
with canvas(device) as draw:
    draw.text((10, 10), "Hello!", fill="white")
```

### Configuration

Edit these variables in `oled_display.py` for your specific OLED:

```python
OLED_MODEL = 'ssd1306'    # Your OLED model
OLED_WIDTH = 128          # Display width
OLED_HEIGHT = 64          # Display height
I2C_ADDRESS = 0x3C        # I2C address
I2C_PORT = 1              # I2C bus number
```

### Running the Demo

```bash
# Activate virtual environment (if using one)
source ~/oled_env/bin/activate

# Run the demo
python oled_display.py

# Or system-wide
python3 oled_display.py
```

## Example Applications

### Display Sensor Data

```python
from oled_display import SimpleOLED
import time

oled = SimpleOLED(model='ssd1306', width=128, height=64)

while True:
    temperature = 25.5  # Get from sensor
    humidity = 60       # Get from sensor
    
    oled.display_text(
        "Sensor Readings:",
        f"Temp: {temperature}°C",
        f"Humidity: {humidity}%"
    )
    time.sleep(2)
```

### Progress Bar

```python
from luma.core.render import canvas
from oled_display import get_device

device = get_device('ssd1306', 128, 64, 0x3C)

for percent in range(0, 101, 10):
    with canvas(device) as draw:
        draw.text((5, 5), "Loading...", fill="white")
        draw.rectangle((5, 25, 122, 40), outline="white", fill="black")
        fill_width = int((117 * percent) / 100)
        draw.rectangle((5, 25, 5 + fill_width, 40), fill="white")
        draw.text((45, 45), f"{percent}%", fill="white")
    time.sleep(0.5)
```

### Display Image

```python
from oled_display import SimpleOLED

oled = SimpleOLED()
oled.show_image("logo.png")  # Display a 128x64 image
```

### Clock Display

```python
from luma.core.render import canvas
from oled_display import get_device
from datetime import datetime
import time

device = get_device('ssd1306', 128, 64, 0x3C)

while True:
    now = datetime.now()
    with canvas(device) as draw:
        draw.text((20, 15), now.strftime("%H:%M:%S"), fill="white")
        draw.text((15, 40), now.strftime("%Y-%m-%d"), fill="white")
    time.sleep(1)
```

## API Reference

### SimpleOLED Class

```python
oled = SimpleOLED(model='ssd1306', width=128, height=64, address=0x3C, port=1)
```

**Methods:**
- `display_text(*lines, clear=True)` - Display multiple lines of text
- `clear()` - Clear the display
- `show_image(image_path)` - Display an image from file
- `set_contrast(value)` - Set contrast (0-255)

### Drawing with luma.oled

```python
with canvas(device) as draw:
    # Text
    draw.text((x, y), "text", fill="white")
    
    # Rectangle
    draw.rectangle((x1, y1, x2, y2), outline="white", fill="black")
    
    # Circle
    draw.ellipse((x1, y1, x2, y2), outline="white", fill="white")
    
    # Line
    draw.line((x1, y1, x2, y2), fill="white", width=1)
    
    # Polygon
    draw.polygon([(x1,y1), (x2,y2), (x3,y3)], outline="white", fill="black")
```

## Determining Your OLED Model

If you're unsure which OLED model you have:

1. **Check the back of the display** - usually printed on PCB
2. **Check product description** from where you purchased it
3. **Try SSD1306 first** - most common model
4. **If SSD1306 doesn't work**, try SH1106

Common indicators:
- **128x64 monochrome** → Usually SSD1306 or SH1106
- **128x32 monochrome** → Usually SSD1306
- **Color display** → SSD1331 or SSD1351

## Troubleshooting

### No Display / Device Not Found

**Check I2C connection:**
```bash
sudo i2cdetect -y 1
```

Should show device at 0x3C or 0x3D.

**Solutions:**
- Verify wiring connections
- Enable I2C: `sudo raspi-config`
- Try different I2C address (0x3C or 0x3D)
- Run with sudo: `sudo python3 oled_display.py`

### Display Shows Garbled Content

**Solutions:**
- Wrong OLED model selected - try different model (ssd1306 vs sh1106)
- Incorrect resolution - verify your display size
- Check I2C bus speed if unstable

### Permission Errors

```bash
sudo python3 oled_display.py
# Or add user to i2c group:
sudo usermod -a -G i2c $USER
# Then logout/login
```

### Import Errors

```bash
# Make sure libraries are installed
pip3 list | grep luma
pip3 list | grep pillow

# Reinstall if needed
pip3 install --upgrade luma.oled pillow --break-system-packages
```

### Display is Dim

```python
# Increase contrast
device.contrast(255)  # Max brightness
```

## Technical Specifications

### SSD1306
- Resolution: 128x64 or 128x32
- Colors: Monochrome (white/blue/yellow)
- Interface: I2C or SPI
- Power: 3.3V or 5V

### SH1106
- Resolution: 128x64
- Colors: Monochrome
- Interface: I2C or SPI
- Power: 3.3V or 5V
- Note: Slightly different command set than SSD1306

## References

- [luma.oled Documentation](https://luma-oled.readthedocs.io/)
- [Pillow (PIL) Documentation](https://pillow.readthedocs.io/)
- [SSD1306 Datasheet](https://cdn-shop.adafruit.com/datasheets/SSD1306.pdf)
- [Raspberry Pi GPIO Pinout](https://pinout.xyz/)

## License

This code is provided as-is for educational and personal use.

## Author

Created: 22 February 2026

## Version History

- v1.0 (2026-02-22): Initial release
  - Support for SSD1306, SH1106, SSD1331, SSD1351
  - Multiple demo examples
  - Simple wrapper class
  - Comprehensive documentation
