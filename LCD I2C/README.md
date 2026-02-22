# LCD I2C Display Controller for Raspberry Pi Zero W

A Python library and example code for controlling a 16x2 LCD display with I2C backpack (PCF8574) using Raspberry Pi Zero W.

## Two Implementation Options

**Option 1: Simple (Recommended) - `lcd_simple.py`**
Uses the popular RPLCD library - much simpler and easier to use.

**Option 2: Custom - `lcd_i2c.py`**
Custom low-level implementation - good for learning how LCD I2C works.

## Features

- ✅ Full control of 16x2 LCD display via I2C
- ✅ Support for custom GPIO pins (GPIO27 for SDA, GPIO17 for SCL)
- ✅ Backlight control
- ✅ Cursor positioning
- ✅ Text display on two lines
- ✅ Display clear and home functions
- ✅ Easy-to-use Python class

## Hardware Requirements

- Raspberry Pi Zero W
- 16x2 LCD Display with I2C backpack (PCF8574)
- Jumper wires
- Power supply for Raspberry Pi

## Pin Configuration

| Component | GPIO Pin | Physical Pin |
|-----------|----------|--------------|
| SDA       | GPIO27   | Pin 13       |
| SCL       | GPIO17   | Pin 11       |
| VCC       | 3.3V     | Pin 1        |
| GND       | GND      | Pin 6        |

See [WIRING.md](WIRING.md) for detailed wiring instructions.

## Installation

### 1. Enable I2C Interface

```bash
sudo raspi-config
# Navigate to: Interface Options -> I2C -> Enable
```

### 2. Install System Dependencies

```bash
sudo apt-get update
sudo apt-get install -y i2c-tools python3-smbus python3-pip
```

### 3. Install Python Dependencies

**Option A: Using Virtual Environment (Recommended)**
```bash
# Create virtual environment
python3 -m venv ~/lcd_env

# Activate virtual environment
source ~/lcd_env/bin/activate

# Install packages
pip install RPLCD smbus2  # For simple version
# OR
pip install smbus2  # For custom version only
```

**Option B: System-wide Installation (Newer Raspberry Pi OS)**
```bash
# For simple version
pip3 install RPLCD smbus2 --break-system-packages

# For custom version
pip3 install smbus2 --break-system-packages
```

**Option C: Try System Packages (Limited availability)**
```bash
sudo apt install python3-smbus
# Note: RPLCD not available via apt, use Option A or B
```

### 4. Configure Custom I2C Bus (for GPIO27/GPIO17)

Add this line to `/boot/config.txt`:

```bash
dtoverlay=i2c-gpio,bus=3,i2c_gpio_sda=27,i2c_gpio_scl=17
```

Then reboot:
```bash
sudo reboot
```

### 5. Verify I2C Connection

```bash
# List I2C buses
ls /dev/i2c*

# Detect I2C devices (use appropriate bus number)
sudo i2cdetect -y 3
```

## Usage

### Simple Version (Recommended)

```python
from lcd_simple import SimpleLCD
import time

# Initialize LCD
lcd = SimpleLCD(address=0x27, port=1)

# Display text
lcd.display("Hello, World!", "RPi Zero W")
time.sleep(3)

# Clean up
lcd.close()
```

### Using RPLCD Library Directly

```python
from RPLCD.i2c import CharLCD
import time

lcd = CharLCD('PCF8574', 0x27, port=1, cols=16, rows=2)
lcd.write_string("Hello, World!")
lcd.crlf()
lcd.write_string("RPi Zero W")
time.sleep(3)
lcd.close()
```

### Custom Implementation (Learning/Advanced)

```python
from lcd_i2c import LCD_I2C
import time

# Initialize LCD (adjust i2c_bus number as needed)
lcd = LCD_I2C(i2c_address=0x27, i2c_bus=3)

# Display text
lcd.write_string("Hello, World!", 0, 0)  # Line 1
lcd.write_string("RPi Zero W", 0, 1)     # Line 2

time.sleep(3)

# Clear display
lcd.clear()

# Close connection
lcd.close()
```

### Running the Demo

**If using virtual environment:**
```bash
# Activate environment first
source ~/lcd_env/bin/activate

# Run the simple version (recommended)
python lcd_simple.py

# Or run the custom implementation
python lcd_i2c.py
```

**If installed system-wide:**
```bash
# Run the simple version (recommended)
python3 lcd_simple.py

# Or run the custom implementation
python3 lcd_i2c.py

# With sudo if permission issues occur
sudo python3 lcd_simple.py
```

## Class Methods

### LCD_I2C Class

#### Initialization
```python
lcd = LCD_I2C(i2c_address=0x27, i2c_bus=1)
```
- `i2c_address`: I2C address of the LCD (default: 0x27, alternatives: 0x3F)
- `i2c_bus`: I2C bus number (custom bus for GPIO27/17)

#### Display Methods

- `clear()` - Clear the entire display
- `home()` - Return cursor to home position (0,0)
- `set_cursor(col, row)` - Set cursor position
  - `col`: Column 0-15
  - `row`: Row 0-1
- `write_string(text, col=0, row=0)` - Write text to display
  - `text`: String to display
  - `col`: Starting column
  - `row`: Row number

#### Control Methods

- `backlight_on()` - Turn backlight on
- `backlight_off()` - Turn backlight off
- `display_on()` - Turn display on
- `display_off()` - Turn display off
- `close()` - Close I2C connection

## Example Applications

### Temperature Display

```python
from lcd_i2c import LCD_I2C
import time

lcd = LCD_I2C(i2c_address=0x27, i2c_bus=3)

while True:
    temperature = 25.5  # Get from sensor
    lcd.clear()
    lcd.write_string("Temperature:", 0, 0)
    lcd.write_string(f"{temperature:.1f} C", 0, 1)
    time.sleep(2)
```

### Scrolling Messages

```python
from lcd_i2c import LCD_I2C
import time

lcd = LCD_I2C(i2c_address=0x27, i2c_bus=3)

messages = [
    ("Line 1 Text", "Line 2 Text"),
    ("Status:", "OK"),
    ("Counter:", "123")
]

for line1, line2 in messages:
    lcd.clear()
    lcd.write_string(line1, 0, 0)
    lcd.write_string(line2, 0, 1)
    time.sleep(2)

lcd.close()
```

## Troubleshooting

### Common I2C Addresses
- 0x27 (most common)
- 0x3F (alternative)

Use `i2cdetect` to find the correct address.

### Permission Errors
Run the script with `sudo`:
```bash
sudo python3 lcd_i2c.py
```

### Display Shows Random Characters
- Adjust the contrast potentiometer on the I2C backpack
- Check power connections
- Verify I2C address

### No Display
- Check backlight is on: `lcd.backlight_on()`
- Verify wiring connections
- Ensure I2C is enabled

### I2C Bus Not Found
- Verify device tree overlay in `/boot/config.txt`
- Check if I2C is enabled: `sudo raspi-config`
- Reboot after configuration changes

## Technical Specifications

- **Display Type**: 16x2 character LCD
- **I2C Interface**: PCF8574 I2C expander
- **Operating Voltage**: 3.3V
- **Communication**: I2C protocol
- **Default I2C Address**: 0x27 or 0x3F
- **Character Size**: 5x8 dots

## References

- [Raspberry Pi GPIO Pinout](https://pinout.xyz/)
- [HD44780 LCD Controller Datasheet](https://www.sparkfun.com/datasheets/LCD/HD44780.pdf)
- [PCF8574 I2C Expander](https://www.nxp.com/docs/en/data-sheet/PCF8574_PCF8574A.pdf)

## License

This code is provided as-is for educational and personal use.

## Author

Created: 22 February 2026

## Version History

- v1.0 (2026-02-22): Initial release
  - Basic LCD control functions
  - Custom GPIO support
  - Example demos included
