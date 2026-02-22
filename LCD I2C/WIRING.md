# Wiring Guide: LCD I2C Display with Raspberry Pi Zero W

## Components Required
- Raspberry Pi Zero W
- 16x2 LCD Display with I2C backpack (PCF8574)
- Jumper wires
- Power supply for Raspberry Pi

## Pin Connections

### LCD I2C Module to Raspberry Pi Zero W

| LCD I2C Pin | RPi Zero W Pin | GPIO Number | Description |
|-------------|----------------|-------------|-------------|
| GND         | Pin 6 (GND)    | -           | Ground      |
| VCC         | Pin 1 (3.3V)   | -           | Power (3.3V)|
| SDA         | Pin 13         | GPIO27      | I2C Data    |
| SCL         | Pin 11         | GPIO17      | I2C Clock   |

## Visual Wiring Diagram

```
LCD I2C Module              Raspberry Pi Zero W
┌─────────────┐            ┌──────────────────┐
│             │            │                  │
│    16x2     │            │   ┌──┬──┐        │
│     LCD     │            │ 1 │  │  │ 2      │
│             │            │ 3 │  │  │ 4      │
│ ┌─────────┐ │            │ 5 │  │  │ 6──────┼──── GND
│ │PCF8574  │ │            │ 7 │  │  │ 8      │
│ │I2C      │ │            │ 9 │  │  │ 10     │
│ └─────────┘ │            │11 │  │  │ 12─────┼──── SCL (GPIO17)
│             │            │13 │  │  │ 14─────┼──── SDA (GPIO27)
│  GND ───────┼────────────┼───│  │  │        │
│  VCC ───────┼────────────┼───│  │  │ (Pin 1)│
│  SDA ───────┼────────────┼───│  │  │ (Pin 13)│
│  SCL ───────┼────────────┼───│  │  │ (Pin 11)│
└─────────────┘            └──────────────────┘
```

## Important Notes

1. **Power**: Connect VCC to 3.3V (Pin 1), NOT 5V. Most I2C LCD modules work with 3.3V, but check your module's specifications.

2. **Custom I2C Bus**: GPIO27 and GPIO17 are NOT the default I2C pins on Raspberry Pi. You'll need to configure a custom I2C bus using device tree overlay.

3. **Alternative - Using Default I2C Pins**: 
   - If you want to use the standard I2C bus, connect:
     - SDA to GPIO2 (Pin 3)
     - SCL to GPIO3 (Pin 5)

## Configuration for Custom I2C Bus (GPIO27/GPIO17)

To use GPIO27 and GPIO17 as I2C pins, add the following to `/boot/config.txt`:

```bash
# Enable I2C on GPIO27 (SDA) and GPIO17 (SCL)
dtoverlay=i2c-gpio,bus=3,i2c_gpio_sda=27,i2c_gpio_scl=17
```

Then reboot:
```bash
sudo reboot
```

After reboot, verify the I2C bus:
```bash
ls /dev/i2c*
```

You should see `/dev/i2c-3` (or another number).

## Finding Your LCD I2C Address

After wiring and enabling I2C, detect the LCD address:

```bash
# For default I2C bus (GPIO2/3)
sudo i2cdetect -y 1

# For custom I2C bus (GPIO27/17) - use the bus number from /dev/i2c-X
sudo i2cdetect -y 3
```

Common I2C addresses:
- 0x27 (most common)
- 0x3F (alternative)

## Testing the Connection

1. Enable I2C interface:
```bash
sudo raspi-config
# Navigate to: Interface Options -> I2C -> Enable
```

2. Install required tools:
```bash
sudo apt-get update
sudo apt-get install -y i2c-tools python3-smbus
```

3. Install Python dependencies:
```bash
pip3 install smbus2
```

4. Run the test script:
```bash
python3 lcd_i2c.py
```

## Troubleshooting

### Issue: "No such file or directory" for I2C bus
- Solution: Make sure I2C is enabled in raspi-config
- For custom GPIO pins, verify the device tree overlay is configured correctly

### Issue: "Remote I/O error"
- Solution: Check your wiring connections
- Verify the I2C address using i2cdetect

### Issue: Display shows random characters
- Solution: Try resetting power to the LCD
- Check if contrast adjustment is needed (potentiometer on I2C backpack)

### Issue: Display is blank
- Solution: Adjust the contrast potentiometer on the I2C backpack
- Check power connections (VCC and GND)
- Verify backlight is on in the code

## Safety Warnings

⚠️ **Important Safety Information**:
- Always power off the Raspberry Pi before making wiring changes
- Double-check all connections before powering on
- Use 3.3V, not 5V, to avoid damaging the Raspberry Pi GPIO pins
- Ensure proper grounding to prevent static discharge
