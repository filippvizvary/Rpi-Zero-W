#!/usr/bin/env python3
"""
OLED Display Controller using luma.oled library
Raspberry Pi Zero W

Supports multiple OLED models:
- SSD1306 (128x64 or 128x32) - Most common, monochrome
- SH1106 (128x64) - Newer than SSD1306, monochrome
- SSD1331 (96x64) - Color OLED
- SSD1351 (128x128) - Color OLED

Install:
  Step 1 - Install system dependencies:
    sudo apt-get install -y libjpeg-dev zlib1g-dev libfreetype6-dev
    
  Step 2 - Install Python packages (choose one):
    Option A (Virtual Environment - Recommended):
      python3 -m venv ~/oled_env
      source ~/oled_env/bin/activate
      pip install luma.oled pillow
      
    Option B (System-wide):
      pip3 install luma.oled pillow --break-system-packages
"""

from luma.core.interface.serial import i2c, spi
from luma.core.render import canvas
from luma.oled.device import ssd1306, sh1106, ssd1331, ssd1351
from PIL import Image, ImageDraw, ImageFont
import time


def get_device(model='ssh1106', width=128, height=64, i2c_address=0x3C, i2c_port=1):
    """
    Initialize OLED display device
    
    Args:
        model: 'ssd1306', 'sh1106', 'ssd1331', or 'ssd1351'
        width: Display width in pixels (128, 96)
        height: Display height in pixels (64, 32, 128)
        i2c_address: I2C address (usually 0x3C or 0x3D)
        i2c_port: I2C bus number (1 for default pins)
    
    Returns:
        Device object
    """
    # Create I2C interface
    serial = i2c(port=i2c_port, address=i2c_address)
    
    # Create device based on model
    if model == 'ssd1306':
        device = ssd1306(serial, width=width, height=height)
    elif model == 'sh1106':
        device = sh1106(serial, width=width, height=height)
    elif model == 'ssd1331':
        # SPI interface typically used for color OLEDs
        # For I2C color OLED, may need different setup
        device = ssd1331(serial, width=width, height=height)
    elif model == 'ssd1351':
        device = ssd1351(serial, width=width, height=height)
    else:
        raise ValueError(f"Unknown model: {model}")
    
    return device


def demo_basic_text(device):
    """Display basic text on OLED"""
    print("Demo: Basic text display")
    
    with canvas(device) as draw:
        draw.rectangle(device.bounding_box, outline="white", fill="black")
        draw.text((10, 5), "Hello, World!", fill="white")
        draw.text((10, 20), "Raspberry Pi", fill="white")
        draw.text((10, 35), "Zero W", fill="white")
        draw.text((10, 50), "OLED Display", fill="white")
    
    time.sleep(3)


def demo_shapes(device):
    """Draw various shapes"""
    print("Demo: Shapes")
    
    with canvas(device) as draw:
        # Rectangle
        draw.rectangle((5, 5, 40, 25), outline="white", fill="black")
        # Filled rectangle
        draw.rectangle((45, 5, 80, 25), outline="white", fill="white")
        # Circle
        draw.ellipse((85, 5, 115, 25), outline="white", fill="black")
        # Line
        draw.line((5, 30, 120, 30), fill="white", width=2)
        # Polygon (triangle)
        draw.polygon([(20, 35), (40, 55), (5, 55)], outline="white", fill="black")
        # Arc
        draw.arc((50, 35, 80, 60), 0, 180, fill="white")
    
    time.sleep(3)


def demo_progress_bar(device):
    """Display animated progress bar"""
    print("Demo: Progress bar")
    
    for percent in range(0, 101, 5):
        with canvas(device) as draw:
            # Title
            draw.text((5, 5), "Loading...", fill="white")
            
            # Progress bar outline
            draw.rectangle((5, 25, 122, 40), outline="white", fill="black")
            
            # Progress bar fill
            fill_width = int((117 * percent) / 100)
            if fill_width > 0:
                draw.rectangle((5, 25, 5 + fill_width, 40), outline="white", fill="white")
            
            # Percentage text
            draw.text((45, 45), f"{percent}%", fill="white")
        
        time.sleep(0.1)
    
    time.sleep(1)


def demo_scrolling_text(device):
    """Scrolling text animation"""
    print("Demo: Scrolling text")
    
    text = "This is scrolling text on OLED display! "
    text_width = len(text) * 8  # Approximate width
    
    for x in range(128, -text_width, -4):
        with canvas(device) as draw:
            draw.text((x, 25), text, fill="white")
        time.sleep(0.05)


def demo_sensor_display(device):
    """Simulate sensor data display"""
    print("Demo: Sensor data display")
    
    import random
    
    for _ in range(10):
        temp = random.uniform(20.0, 30.0)
        humidity = random.uniform(40.0, 70.0)
        pressure = random.uniform(1000.0, 1020.0)
        
        with canvas(device) as draw:
            # Title
            draw.rectangle((0, 0, 127, 12), outline="white", fill="white")
            draw.text((30, 2), "Sensor Data", fill="black")
            
            # Temperature
            draw.text((5, 18), "Temp:", fill="white")
            draw.text((50, 18), f"{temp:.1f}°C", fill="white")
            
            # Humidity
            draw.text((5, 32), "Humid:", fill="white")
            draw.text((50, 32), f"{humidity:.1f}%", fill="white")
            
            # Pressure
            draw.text((5, 46), "Press:", fill="white")
            draw.text((50, 46), f"{pressure:.0f}hPa", fill="white")
        
        time.sleep(1)


def demo_big_text(device):
    """Display large text using custom font"""
    print("Demo: Large text")
    
    with canvas(device) as draw:
        # Try to load a larger font, fallback to default
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
            draw.text((10, 20), "BIG!", fill="white", font=font)
        except:
            # Fallback to default font with multiple lines
            draw.text((20, 10), "HELLO", fill="white")
            draw.text((20, 25), "WORLD", fill="white")
            draw.text((20, 40), "OLED!", fill="white")
    
    time.sleep(3)


def demo_inverted_display(device):
    """Show inverted/contrast effect"""
    print("Demo: Display contrast toggle")
    
    for _ in range(3):
        with canvas(device) as draw:
            draw.text((20, 25), "Normal Display", fill="white")
        time.sleep(1)
        
        device.contrast(128)  # Lower contrast
        time.sleep(1)
        
        device.contrast(255)  # Full contrast
        time.sleep(1)


def demo_clock(device):
    """Display a simple clock"""
    print("Demo: Clock display")
    
    from datetime import datetime
    
    for _ in range(10):
        now = datetime.now()
        
        with canvas(device) as draw:
            # Time
            time_str = now.strftime("%H:%M:%S")
            draw.text((20, 15), time_str, fill="white")
            
            # Date
            date_str = now.strftime("%Y-%m-%d")
            draw.text((15, 40), date_str, fill="white")
        
        time.sleep(1)


def main():
    """Main demo function"""
    
    print("OLED Display Test (using luma.oled library)")
    print("="*50)
    
    # Configuration - ADJUST THESE FOR YOUR DISPLAY
    OLED_MODEL = 'ssd1306'  # Change to: 'ssd1306', 'sh1106', 'ssd1331', 'ssd1351'
    OLED_WIDTH = 128
    OLED_HEIGHT = 64
    I2C_ADDRESS = 0x3C  # Try 0x3D if 0x3C doesn't work
    I2C_PORT = 1  # Use 3 if using custom I2C bus on GPIO27/17
    
    print(f"\nConfiguration:")
    print(f"  Model: {OLED_MODEL}")
    print(f"  Resolution: {OLED_WIDTH}x{OLED_HEIGHT}")
    print(f"  I2C Address: 0x{I2C_ADDRESS:02X}")
    print(f"  I2C Port: {I2C_PORT}")
    print()
    
    try:
        # Initialize device
        print("Initializing OLED display...")
        device = get_device(
            model=OLED_MODEL,
            width=OLED_WIDTH,
            height=OLED_HEIGHT,
            i2c_address=I2C_ADDRESS,
            i2c_port=I2C_PORT
        )
        
        print("Display initialized successfully!")
        print("\nRunning demos...\n")
        
        # Clear display
        device.clear()
        
        # Run demos
        demo_basic_text(device)
        device.clear()
        
        demo_shapes(device)
        device.clear()
        
        demo_progress_bar(device)
        device.clear()
        
        demo_scrolling_text(device)
        device.clear()
        
        demo_sensor_display(device)
        device.clear()
        
        demo_big_text(device)
        device.clear()
        
        demo_inverted_display(device)
        device.clear()
        
        demo_clock(device)
        device.clear()
        
        # Final message
        with canvas(device) as draw:
            draw.text((15, 20), "Demo Complete!", fill="white")
            draw.text((30, 40), "Goodbye!", fill="white")
        
        time.sleep(3)
        device.clear()
        
        print("\nDemo completed successfully!")
        
    except FileNotFoundError:
        print("\nError: I2C bus not found!")
        print("Make sure I2C is enabled on your Raspberry Pi.")
        print("Run: sudo raspi-config -> Interface Options -> I2C -> Enable")
        
    except PermissionError:
        print("\nError: Permission denied!")
        print("Run the script with sudo: sudo python3 oled_display.py")
        
    except OSError as e:
        print(f"\nError: {e}")
        print("\nTroubleshooting:")
        print("1. Check I2C address with: sudo i2cdetect -y 1")
        print("2. Common addresses: 0x3C or 0x3D")
        print("3. Verify wiring connections")
        print("4. Make sure you selected the correct OLED model")
        
    except ImportError as e:
        print(f"\nError: {e}")
        print("Install required libraries:")
        print("  pip3 install luma.oled pillow --break-system-packages")
        
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        device.clear()


# Simple wrapper class for easier usage
class SimpleOLED:
    """Simplified wrapper around luma.oled for easier usage"""
    
    def __init__(self, model='ssd1306', width=128, height=64, address=0x3C, port=1):
        """
        Initialize OLED display
        
        Args:
            model: Display model ('ssd1306', 'sh1106', etc.)
            width: Display width in pixels
            height: Display height in pixels
            address: I2C address
            port: I2C bus number
        """
        self.device = get_device(model, width, height, address, port)
        self.width = width
        self.height = height
    
    def display_text(self, *lines, clear=True):
        """
        Display multiple lines of text
        
        Args:
            *lines: Text lines to display
            clear: Clear display before drawing
        """
        if clear:
            self.device.clear()
        
        with canvas(self.device) as draw:
            y = 5
            for line in lines:
                draw.text((5, y), str(line), fill="white")
                y += 15
    
    def clear(self):
        """Clear the display"""
        self.device.clear()
    
    def show_image(self, image_path):
        """Display an image from file"""
        image = Image.open(image_path).convert("1")
        self.device.display(image)
    
    def set_contrast(self, value):
        """Set display contrast (0-255)"""
        self.device.contrast(value)


def simple_example():
    """Simple usage example"""
    
    # Initialize OLED (adjust model and size for your display)
    oled = SimpleOLED(model='ssd1306', width=128, height=64, address=0x3C)
    
    # Display text
    oled.display_text("Hello!", "OLED Display", "RPi Zero W")
    time.sleep(3)
    
    # Display sensor data
    oled.display_text("Temperature:", "  25.5°C", "Humidity:", "  60%")
    time.sleep(3)
    
    # Clear display
    oled.clear()


if __name__ == "__main__":
    # Run the full demo
    main()
    
    # Or use the simple example
    # simple_example()
