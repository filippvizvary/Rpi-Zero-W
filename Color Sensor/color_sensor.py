#!/usr/bin/env python3
"""
TCS3200 Color Sensor Reader for Raspberry Pi Zero W
Reads RGB values from the sensor and displays them
"""

import RPi.GPIO as GPIO
import time
import json
import os
import sys
import select
import tty
import termios

# Pin definitions - adjust these to match your wiring
OE = 4    # Output Enable (LOW=enabled, HIGH=disabled)
S0 = 17   # Frequency scaling
S1 = 27   # Frequency scaling
S2 = 22   # Color filter selection
S3 = 23   # Color filter selection
OUT = 24  # Frequency output from sensor

# Calibration values (will be loaded from file or set during calibration)
calibration = {
    'white': {'r': 100, 'g': 100, 'b': 100},
    'black': {'r': 10, 'g': 10, 'b': 10}
}

CALIBRATION_FILE = 'color_sensor_calibration.json'

# Frequency scaling (S0, S1):
# LOW, LOW = Off
# LOW, HIGH = 2%
# HIGH, LOW = 20%
# HIGH, HIGH = 100%

def setup():
    """Initialize GPIO pins"""
    GPIO.setmode(GPIO.BCM)
    GPIO.setwarnings(False)
    
    # Set up outputs
    GPIO.setup(OE, GPIO.OUT)
    GPIO.setup(S0, GPIO.OUT)
    GPIO.setup(S1, GPIO.OUT)
    GPIO.setup(S2, GPIO.OUT)
    GPIO.setup(S3, GPIO.OUT)
    
    # Set up input
    GPIO.setup(OUT, GPIO.IN, pull_up_down=GPIO.PUD_UP)
    
    # Enable sensor (OE = LOW)
    GPIO.output(OE, GPIO.LOW)
    
    # Set frequency scaling to 20% (easier for Pi to read)
    GPIO.output(S0, GPIO.HIGH)
    GPIO.output(S1, GPIO.LOW)
    
    print("Color sensor initialized!")

def enable_sensor():
    """Enable the color sensor (turn on)"""
    GPIO.output(OE, GPIO.LOW)
    time.sleep(0.05)  # Wait for sensor to stabilize

def disable_sensor():
    """Disable the color sensor (turn off, saves power)"""
    GPIO.output(OE, GPIO.HIGH)

def read_frequency(sample_time=0.1):
    """
    Read frequency from the OUT pin
    sample_time: time in seconds to count pulses
    """
    pulse_count = 0
    start_time = time.time()
    end_time = start_time + sample_time
    
    # Wait for initial state
    prev_state = GPIO.input(OUT)
    
    # Count rising edges for the sample time
    while time.time() < end_time:
        current_state = GPIO.input(OUT)
        if current_state == GPIO.HIGH and prev_state == GPIO.LOW:
            pulse_count += 1
        prev_state = current_state
    
    # Calculate frequency
    frequency = pulse_count / sample_time
    return frequency

def read_color(sample_time=0.1):
    """
    Read RGB values from the sensor
    Returns: (red_freq, green_freq, blue_freq)
    """
    # Read RED (S2=LOW, S3=LOW)
    GPIO.output(S2, GPIO.LOW)
    GPIO.output(S3, GPIO.LOW)
    time.sleep(0.05)
    red = read_frequency(sample_time)
    
    # Read GREEN (S2=HIGH, S3=HIGH)
    GPIO.output(S2, GPIO.HIGH)
    GPIO.output(S3, GPIO.HIGH)
    time.sleep(0.05)
    green = read_frequency(sample_time)
    
    # Read BLUE (S2=LOW, S3=HIGH)
    GPIO.output(S2, GPIO.LOW)
    GPIO.output(S3, GPIO.HIGH)
    time.sleep(0.05)
    blue = read_frequency(sample_time)
    
    return (red, green, blue)

def normalize_rgb(red, green, blue):
    """
    Normalize RGB frequencies to 0-255 range using calibration values
    """
    def normalize_channel(freq, white_cal, black_cal):
        # Handle both cases: white > black OR black > white
        cal_range = abs(white_cal - black_cal)
        
        if cal_range == 0:
            return 128  # Middle value if no range
        
        # Determine if higher frequency means brighter
        if white_cal > black_cal:
            # Normal case: higher freq = brighter
            freq = max(min(freq, white_cal), black_cal)
            normalized = ((freq - black_cal) / cal_range) * 255
        else:
            # Inverted case: lower freq = brighter (for some channels)
            freq = max(min(freq, black_cal), white_cal)
            normalized = ((black_cal - freq) / cal_range) * 255
        
        return int(max(0, min(255, normalized)))
    
    r = normalize_channel(red, calibration['white']['r'], calibration['black']['r'])
    g = normalize_channel(green, calibration['white']['g'], calibration['black']['g'])
    b = normalize_channel(blue, calibration['white']['b'], calibration['black']['b'])
    
    return (r, g, b)

def save_calibration():
    """Save calibration data to file"""
    with open(CALIBRATION_FILE, 'w') as f:
        json.dump(calibration, f, indent=2)
    print(f"Calibration saved to {CALIBRATION_FILE}")

def load_calibration():
    """Load calibration data from file"""
    global calibration
    if os.path.exists(CALIBRATION_FILE):
        with open(CALIBRATION_FILE, 'r') as f:
            calibration = json.load(f)
        print(f"Calibration loaded from {CALIBRATION_FILE}")
        return True
    return False

def calibrate():
    """Run calibration procedure"""
    print("\n" + "="*50)
    print("COLOR SENSOR CALIBRATION")
    print("="*50)
    
    # Calibrate white
    input("\nPoint sensor at WHITE surface and press Enter...")
    time.sleep(0.5)
    samples = []
    for i in range(5):
        r, g, b = read_color(sample_time=0.1)
        samples.append((r, g, b))
        time.sleep(0.2)
    
    # Average the samples
    avg_r = sum(s[0] for s in samples) / len(samples)
    avg_g = sum(s[1] for s in samples) / len(samples)
    avg_b = sum(s[2] for s in samples) / len(samples)
    
    calibration['white'] = {'r': avg_r, 'g': avg_g, 'b': avg_b}
    print(f"White calibrated: R={avg_r:.1f}, G={avg_g:.1f}, B={avg_b:.1f}")
    
    # Calibrate black
    input("\nPoint sensor at BLACK surface and press Enter...")
    time.sleep(0.5)
    samples = []
    for i in range(5):
        r, g, b = read_color(sample_time=0.1)
        samples.append((r, g, b))
        time.sleep(0.2)
    
    # Average the samples
    avg_r = sum(s[0] for s in samples) / len(samples)
    avg_g = sum(s[1] for s in samples) / len(samples)
    avg_b = sum(s[2] for s in samples) / len(samples)
    
    calibration['black'] = {'r': avg_r, 'g': avg_g, 'b': avg_b}
    print(f"Black calibrated: R={avg_r:.1f}, G={avg_g:.1f}, B={avg_b:.1f}")
    
    save_calibration()
    print("\n✓ Calibration complete!")
    print("="*50 + "\n")

def get_color_name(r, g, b):
    """
    Identify the closest color name based on RGB values
    """
    # Define color thresholds
    brightness = (r + g + b) / 3
    
    # Very dark or very bright
    if brightness < 40:
        return "Black"
    if brightness > 215 and abs(r - g) < 30 and abs(g - b) < 30:
        return "White"
    
    # Determine dominant color
    max_val = max(r, g, b)
    
    # Grayscale
    if abs(r - g) < 30 and abs(g - b) < 30:
        if brightness < 100:
            return "Dark Gray"
        elif brightness < 170:
            return "Gray"
        else:
            return "Light Gray"
    
    # Color identification
    if r > g and r > b:
        if g > 100 and b < 100:
            return "Yellow" if g > 150 else "Orange"
        elif b > 100:
            return "Magenta" if b > 150 else "Pink"
        else:
            return "Red"
    elif g > r and g > b:
        if r > 100:
            return "Yellow" if r > 150 else "Lime"
        elif b > 100:
            return "Cyan" if b > 150 else "Teal"
        else:
            return "Green"
    elif b > r and b > g:
        if r > 100:
            return "Magenta" if r > 150 else "Purple"
        elif g > 100:
            return "Cyan" if g > 150 else "Sky Blue"
        else:
            return "Blue"
    
    return "Unknown"

def display_color_block(r, g, b):
    """
    Display a colored block in the terminal using ANSI escape codes
    """
    # ANSI escape code for RGB background color
    color_code = f"\033[48;2;{r};{g};{b}m"
    reset_code = "\033[0m"
    
    # Create a color block (8 spaces wide, 2 lines tall)
    block = f"{color_code}        {reset_code}"
    
    return block

def get_keypress():
    """
    Check if a key has been pressed (non-blocking)
    Returns the key character or None
    """
    if select.select([sys.stdin], [], [], 0)[0]:
        return sys.stdin.read(1)
    return None

def main():
    """Main program loop"""
    measuring = False
    old_settings = None
    
    try:
        setup()
        
        # Check if we should run in debug mode
        print("\nOptions:")
        print("1. Run with calibration (normal mode)")
        print("2. Show raw frequencies (debug mode)")
        choice = input("Choose mode (1/2, default=1): ").strip() or "1"
        
        debug_mode = (choice == "2")
        
        if not debug_mode:
            # Load or create calibration
            if not load_calibration():
                print("\nNo calibration found. Running calibration...")
                calibrate()
            else:
                print("\nCalibration loaded.")
        
        # Set terminal to non-blocking mode for keypress detection
        old_settings = termios.tcgetattr(sys.stdin)
        tty.setcbreak(sys.stdin.fileno())
        
        print("\n" + "="*50)
        print("INTERACTIVE COLOR SENSOR")
        print("="*50)
        print("Press 'p' to start measuring")
        print("Press 'o' to stop and turn off sensor")
        print("Press 'q' to quit")
        print("="*50 + "\n")
        
        # Start with sensor disabled
        disable_sensor()
        
        while True:
            # Check for keypress
            key = get_keypress()
            
            if key == 'p' and not measuring:
                print("\n▶ Starting measurement...\n")
                enable_sensor()
                measuring = True
            elif key == 'o' and measuring:
                print("\n■ Stopping and turning off sensor...\n")
                disable_sensor()
                measuring = False
            elif key == 'q':
                print("\nExiting...")
                break
            
            # Read and display color if measuring
            if measuring:
                # Read raw frequencies
                red, green, blue = read_color(sample_time=0.1)
                
                if debug_mode:
                    # Debug mode: show raw frequencies only
                    print(f"Raw Frequencies - R: {red:.1f} Hz, G: {green:.1f} Hz, B: {blue:.1f} Hz")
                    print("-" * 50)
                else:
                    # Normal mode: show calibrated colors
                    # Normalize to RGB values
                    r, g, b = normalize_rgb(red, green, blue)
                    
                    # Get color name
                    color_name = get_color_name(r, g, b)
                    
                    # Display results
                    print(f"Raw Frequencies - R: {red:.1f} Hz, G: {green:.1f} Hz, B: {blue:.1f} Hz")
                    print(f"RGB Values      - R: {r}, G: {g}, B: {b}")
                    print(f"Hex Color       - #{r:02X}{g:02X}{b:02X}")
                    print(f"Color Name      - {color_name}")
                    print(f"Color Preview   - {display_color_block(r, g, b)} {display_color_block(r, g, b)}")
                    print("-" * 50)
                
                time.sleep(1)
            else:
                time.sleep(0.1)  # Small delay when not measuring
    
    except KeyboardInterrupt:
        print("\nExiting...")
    finally:
        # Restore terminal settings
        if old_settings:
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
        disable_sensor()
        GPIO.cleanup()
        print("GPIO cleaned up")

if __name__ == "__main__":
    main()
