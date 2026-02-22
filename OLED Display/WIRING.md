# Wiring Guide: OLED Display with Raspberry Pi Zero W

## Components Required
- Raspberry Pi Zero W
- OLED Display (I2C interface)
  - Common models: SSD1306, SH1106, SSD1331, SSD1351
- Jumper wires (4 wire connections needed)
- Power supply for Raspberry Pi

## Pin Connections (Default I2C)

### OLED Module to Raspberry Pi Zero W

| OLED Pin | RPi Zero W Pin | GPIO Number | Description     |
|----------|----------------|-------------|-----------------|
| GND      | Pin 6 (GND)    | -           | Ground          |
| VCC      | Pin 1 (3.3V)   | -           | Power (3.3V)    |
| SDA      | Pin 3          | GPIO2       | I2C Data Line   |
| SCL      | Pin 5          | GPIO3       | I2C Clock Line  |

**Alternative Ground/Power Pins:**
- VCC can also use Pin 17 (3.3V)
- GND can also use Pin 9, 14, 20, 25, 30, 34, or 39

## Visual Wiring Diagram

```
OLED Display Module         Raspberry Pi Zero W
┌─────────────────┐        ┌──────────────────┐
│                 │        │                  │
│   128 x 64      │        │   ┌──┬──┐        │
│     OLED        │        │ 1 │○ │○ │ 2      │  Pin 1: 3.3V → VCC
│                 │        │ 3 │○ │○ │ 4      │  Pin 3: SDA  → SDA
│                 │        │ 5 │○ │○ │ 6──────┼──Pin 6: GND  → GND
│  ┌────────┐     │        │ 7 │○ │○ │ 8      │  Pin 5: SCL  → SCL
│  │SSD1306 │     │        │ 9 │○ │○ │ 10     │
│  │I2C     │     │        │   │  │  │        │
│  └────────┘     │        │   │  │  │        │
│                 │        │   │  │  │        │
│  VCC ───────────┼────────┼───┘  │  │        │
│  GND ───────────┼────────┼──────┘  │        │
│  SCL ───────────┼────────┼─────────┘        │
│  SDA ───────────┼────────┼──────────────────┘
└─────────────────┘        └──────────────────┘
```

## Pin Connection Summary

**Simple 4-wire connection:**
1. **VCC** (OLED) → **3.3V** (Pi Pin 1)
2. **GND** (OLED) → **GND** (Pi Pin 6)
3. **SDA** (OLED) → **GPIO2** (Pi Pin 3)
4. **SCL** (OLED) → **GPIO3** (Pi Pin 5)

## Important Notes

### 1. Voltage
- **Always use 3.3V**, NOT 5V (Pin 2 or 4)
- Most OLED modules work with 3.3V
- Some modules have voltage regulators and can handle 5V, but 3.3V is safer
- Check your module's specifications

### 2. I2C Address
Common I2C addresses for OLED displays:
- **0x3C** (60 decimal) - Most common
- **0x3D** (61 decimal) - Alternative

To find your display's address:
```bash
sudo i2cdetect -y 1
```

### 3. Display Model Identification

**Check the back of your OLED module** for markings:
- "SSD1306" - Most common 128x64 or 128x32 monochrome
- "SH1106" - Newer 128x64 monochrome
- "SSD1331" - 96x64 color OLED
- "SSD1351" - 128x128 color OLED

### 4. Pull-up Resistors
- I2C requires pull-up resistors on SDA and SCL lines
- Raspberry Pi has built-in pull-ups (1.8kΩ) on GPIO2/GPIO3
- Many OLED modules also include pull-ups
- No external resistors needed in most cases

## Custom GPIO Pins (Optional)

If you want to use different GPIO pins instead of the default I2C pins:

### Using GPIO27 (SDA) and GPIO17 (SCL)

Add to `/boot/config.txt`:
```bash
dtoverlay=i2c-gpio,bus=3,i2c_gpio_sda=27,i2c_gpio_scl=17
```

Then update the code to use `port=3` instead of `port=1`.

**Pin connections:**
| OLED Pin | RPi Zero W Pin | GPIO Number |
|----------|----------------|-------------|
| SDA      | Pin 13         | GPIO27      |
| SCL      | Pin 11         | GPIO17      |
| VCC      | Pin 1          | 3.3V        |
| GND      | Pin 6          | GND         |

## Setup and Configuration

### 1. Enable I2C Interface

```bash
sudo raspi-config
```
Navigate to: **Interface Options → I2C → Enable**

Reboot:
```bash
sudo reboot
```

### 2. Install I2C Tools

```bash
sudo apt-get update
sudo apt-get install -y i2c-tools
```

### 3. Verify Connection

After wiring, check if the display is detected:

```bash
# List I2C buses
ls /dev/i2c*

# Scan for I2C devices on bus 1
sudo i2cdetect -y 1
```

**Expected output:**
```
     0  1  2  3  4  5  6  7  8  9  a  b  c  d  e  f
00:          -- -- -- -- -- -- -- -- -- -- -- -- -- 
10: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- 
20: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- 
30: -- -- -- -- -- -- -- -- -- -- -- -- 3c -- -- -- 
40: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- 
50: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- 
60: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- 
70: -- -- -- -- -- -- -- --
```

The `3c` indicates a device at address 0x3C.

## Troubleshooting

### Issue: No device detected with i2cdetect

**Solutions:**
1. Check all wire connections
2. Verify I2C is enabled: `sudo raspi-config`
3. Try different I2C bus: `sudo i2cdetect -y 0`
4. Check power connections (VCC and GND)
5. Ensure display is powered on (some have power switch)

### Issue: Multiple addresses showing

- This is normal if you have multiple I2C devices
- Find the correct one by disconnecting other devices

### Issue: Display powers on but not detected

**Solutions:**
1. Check SDA and SCL connections (may be swapped)
2. Verify you're using 3.3V, not 5V or vice versa
3. Clean GPIO pins and connector
4. Try different jumper wires

### Issue: Display detected but shows nothing

**Solutions:**
1. Wrong display model in code - try different model
2. Wrong resolution configured
3. OLED may need contrast adjustment in code
4. Try different I2C address (0x3C vs 0x3D)

## Safety Warnings

⚠️ **Important Safety Information:**
- Always power off the Raspberry Pi before making wiring changes
- Double-check all connections before powering on
- **Use 3.3V unless your module specifically requires 5V**
- Applying 5V to a 3.3V-only OLED can permanently damage it
- Ensure proper grounding to prevent static discharge
- Don't hot-plug the display (connect/disconnect while powered)

## Multiple I2C Devices

You can connect multiple I2C devices to the same SDA/SCL lines as long as they have different addresses:

```
RPi GPIO2 (SDA) ─┬─ OLED (0x3C)
                 └─ LCD (0x27)

RPi GPIO3 (SCL) ─┬─ OLED
                 └─ LCD
```

Make sure each device has a unique I2C address.

## Performance Notes

- **I2C Speed:** Default is 100kHz, can be increased to 400kHz
- **Frame Rate:** ~60 FPS possible with SSD1306 at 128x64
- **Wire Length:** Keep I2C wires short (< 30cm recommended) for reliability
- **Interference:** Avoid running I2C wires parallel to power cables

## Common OLED Module Types

### Type 1: 4-Pin Module (I2C only)
Pins: GND, VCC, SCL, SDA

### Type 2: 7-Pin Module (I2C + SPI)
Additional pins for SPI mode (DC, RESET, CS)
- Can use in I2C mode by only connecting 4 wires

### Type 3: Built-in level shifter
Has voltage regulator, can accept 5V on VCC
- Still use 3.3V I2C signals (GPIO2/GPIO3)

Check your module documentation to identify the type!
