#!/usr/bin/env python3
"""
LCD I2C Display Controller using RPLCD library
Raspberry Pi Zero W with custom GPIO pins

Hardware:
- 16x2 LCD with I2C backpack (PCF8574)
- SDA: GPIO27
- SCL: GPIO17

Install (choose one option):
  Option 1 (Recommended - Virtual Environment):
    python3 -m venv ~/lcd_env
    source ~/lcd_env/bin/activate
    pip install RPLCD smbus2
    
  Option 2 (System-wide):
    pip3 install RPLCD smbus2 --break-system-packages
"""

from RPLCD.i2c import CharLCD
import time


def main():
    """Example usage of LCD I2C display with RPLCD library"""
    
    print("LCD I2C Display Test (using RPLCD library)")
    print("="*40)
    
    try:
        # Initialize LCD
        # i2c_expander: 'PCF8574' is most common for cheap I2C backpacks
        # address: 0x27 (try 0x3F if this doesn't work)
        # port: 1 for default I2C, or custom port number for GPIO27/17
        lcd = CharLCD(
            i2c_expander='PCF8574',
            address=0x27,
            port=1,  # Change to 3 if using custom I2C bus on GPIO27/17
            cols=16,
            rows=2,
            dotsize=8,
            charmap='A02',
            auto_linebreaks=True
        )
        
        # Clear display
        lcd.clear()
        
        print("Display initialized successfully!")
        print("\n*** IMPORTANT: If you don't see any text on the LCD, ***")
        print("*** adjust the contrast potentiometer (small blue/white screw) ***")
        print("*** on the back of the I2C module with a small screwdriver. ***\n")
        
        # Display welcome message
        print("Writing 'Hello, World!' to line 1...")
        lcd.write_string("Hello, World!")
        lcd.crlf()  # Go to next line
        print("Writing 'RPi Zero W' to line 2...")
        lcd.write_string("RPi Zero W")
        
        time.sleep(3)
        
        # Test backlight
        print("Testing backlight...")
        lcd.backlight_enabled = False
        time.sleep(1)
        lcd.backlight_enabled = True
        time.sleep(1)
        
        # Scrolling text demo
        print("Scrolling text demo...")
        messages = [
            ("Temperature:", "25.5 C"),
            ("Humidity:", "60%"),
            ("Pressure:", "1013 hPa"),
            ("Status:", "OK")
        ]
        
        for msg1, msg2 in messages:
            lcd.clear()
            lcd.write_string(msg1)
            lcd.crlf()
            lcd.write_string(msg2)
            time.sleep(2)
        
        # Counter demo
        print("Counter demo...")
        lcd.clear()
        lcd.write_string("Counter:")
        
        for i in range(10, -1, -1):
            lcd.cursor_pos = (1, 0)  # Move to row 1, column 0
            lcd.write_string(f"{i:02d}  ")
            time.sleep(0.5)
        
        # Cursor positioning demo
        print("Cursor positioning demo...")
        lcd.clear()
        lcd.cursor_pos = (0, 0)  # Row 0, Column 0
        lcd.write_string("Row 0, Col 0")
        lcd.cursor_pos = (1, 0)  # Row 1, Column 0
        lcd.write_string("Row 1, Col 0")
        time.sleep(2)
        
        # Center text
        lcd.clear()
        text1 = "Centered"
        text2 = "Text!"
        lcd.cursor_pos = (0, (16 - len(text1)) // 2)
        lcd.write_string(text1)
        lcd.cursor_pos = (1, (16 - len(text2)) // 2)
        lcd.write_string(text2)
        time.sleep(2)
        
        # Final message
        lcd.clear()
        lcd.write_string("Demo Complete!")
        lcd.crlf()
        lcd.write_string("Goodbye!")
        time.sleep(2)
        
        # Clean up
        lcd.clear()
        lcd.backlight_enabled = False
        lcd.close(clear=True)
        
        print("\nDemo completed successfully!")
        
    except FileNotFoundError:
        print("\nError: I2C bus not found!")
        print("Make sure I2C is enabled on your Raspberry Pi.")
        print("Run: sudo raspi-config -> Interface Options -> I2C -> Enable")
        
    except PermissionError:
        print("\nError: Permission denied!")
        print("Run the script with sudo: sudo python3 lcd_simple.py")
        
    except OSError as e:
        print(f"\nError: {e}")
        print("Check your I2C address (try 0x27 or 0x3F)")
        print("Use 'i2cdetect -y 1' to find the correct address")
        
    except ImportError:
        print("\nError: RPLCD library not installed!")
        print("Install it with: pip3 install RPLCD smbus2")
        
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        lcd.clear()
        lcd.backlight_enabled = False
        lcd.close(clear=True)


# Simple helper class for easier usage
class SimpleLCD:
    """Simplified wrapper around RPLCD for easier usage"""
    
    def __init__(self, address=0x27, port=1):
        """
        Initialize LCD display
        
        Args:
            address: I2C address (0x27 or 0x3F)
            port: I2C bus number (1 for default, 3 for GPIO27/17)
        """
        self.lcd = CharLCD(
            i2c_expander='PCF8574',
            address=address,
            port=port,
            cols=16,
            rows=2,
            dotsize=8,
            charmap='A02',
            auto_linebreaks=True
        )
    
    def display(self, line1="", line2=""):
        """
        Display text on both lines
        
        Args:
            line1: Text for first line (max 16 chars)
            line2: Text for second line (max 16 chars)
        """
        self.lcd.clear()
        self.lcd.write_string(line1[:16])
        if line2:
            self.lcd.crlf()
            self.lcd.write_string(line2[:16])
    
    def clear(self):
        """Clear the display"""
        self.lcd.clear()
    
    def backlight(self, on=True):
        """Turn backlight on or off"""
        self.lcd.backlight_enabled = on
    
    def close(self):
        """Close the display"""
        self.lcd.close(clear=True)


def simple_example():
    """Simple usage example"""
    
    # Initialize LCD
    lcd = SimpleLCD(address=0x27, port=1)
    
    # Display text
    lcd.display("Hello!", "Welcome")
    time.sleep(2)
    
    # Display temperature
    lcd.display("Temperature:", "25.5 C")
    time.sleep(2)
    
    # Turn off backlight and close
    lcd.backlight(False)
    lcd.close()


if __name__ == "__main__":
    # Run the full demo
    main()
    
    # Or use the simple example
    # simple_example()
