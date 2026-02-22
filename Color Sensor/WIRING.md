# TCS3200 Color Sensor Wiring Guide

## Pin Connections

Connect your TCS3200 sensor to the Raspberry Pi Zero W as follows:

| TCS3200 Pin | RPi Zero Pin | BCM GPIO | Description |
|-------------|--------------|----------|-------------|
| VCC         | Pin 1        | 3.3V     | Power supply |
| GND         | Pin 6        | GND      | Ground |
| OE          | Pin 7        | GPIO 4   | Output Enable (LOW=on, HIGH=off) |
| S0          | Pin 11       | GPIO 17  | Frequency scaling bit 0 |
| S1          | Pin 13       | GPIO 27  | Frequency scaling bit 1 |
| S2          | Pin 15       | GPIO 22  | Color filter select bit 0 |
| S3          | Pin 16       | GPIO 23  | Color filter select bit 1 |
| OUT         | Pin 18       | GPIO 24  | Frequency output |

## Wiring Notes

1. **Power**: Connect VCC to 3.3V (safer) or 5V. The TCS3200 accepts both, but 3.3V is recommended for direct GPIO connection.

2. **OE (Output Enable)**: Connected to GPIO 4 for software control. Set LOW to enable sensor, HIGH to disable and save power.

3. **Color Filter Selection** (S2, S3):
   - S2=LOW, S3=LOW → Red filter
   - S2=HIGH, S3=HIGH → Green filter
   - S2=LOW, S3=HIGH → Blue filter
   - S2=HIGH, S3=LOW → Clear (no filter)

4. **Frequency Scaling** (S0, S1):
   - S0=LOW, S1=LOW → Power down
   - S0=LOW, S1=HIGH → 2% scaling
   - S0=HIGH, S1=LOW → 20% scaling (recommended)
   - S0=HIGH, S1=HIGH → 100% scaling

## Sensor Power Control

The sensor can be turned on/off programmatically using the OE pin:

```python
from color_sensor import enable_sensor, disable_sensor

# Turn sensor off to save power
disable_sensor()

# Turn sensor back on when needed
enable_sensor()
```

This is useful for saving power when the sensor isn't actively reading colors.

- Place the sensor **2-10mm** from the surface you want to measure
- Ensure consistent lighting for accurate readings
- A white LED on the sensor module provides illumination

## Physical Layout Reference

```
Raspberry Pi Zero W (top view):
    3.3V [ 1] [ 2] 5V
         [ 3] [ 4] 5V
         [ 5] [ 6] GND      ← GND
  GPIO 4 [ 7] [ 8]          ← OE
     GND [ 9] [10]
GPIO 17 [11] [12]          ← S0
GPIO 27 [13] [14] GND
GPIO 22 [15] [16] GPIO 23  ← S2 and S3
    3.3V [17] [18] GPIO 24  ← OUT
         [19] [20] GND
```
