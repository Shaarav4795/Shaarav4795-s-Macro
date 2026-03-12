"""
KMK Firmware for shaarav4795's Macro Pad
Hardware: Seeed XIAO RP2040
Features:
  - 3x3 Key Matrix (8 keys total)
  - OLED Display (SSD1306 0.91")
  - Rotary Encoder (Volume Control: rotate, mute on press)
  - 8x NeoPixel RGB LEDs (SK6812MINI-E chained: D18→D9→D10→D11→D12→D13→D14→D15)

Drop this file on your XIAO RP2040 running CircuitPython with KMK installed.

XIAO RP2040 Pin Map:
  D0=GPIO0, D1=GPIO1, D2=GPIO2, D3=GPIO3, D4=GPIO4, D5=GPIO5
  D6=GPIO6(SDA), D7=GPIO7(SCL), D8=GPIO8, D9=GPIO9
  D10=GPIO26, D11=GPIO27, D12=GPIO28, D13=GPIO29
"""

import board
import busio
import time
from kmk.kmk_keyboard import KMKKeyboard
from kmk.keys import KC
from kmk.modules.encoder import EncoderHandler
from kmk.extensions.neopixel import NeoPixel
from kmk.scanners import DiodeOrientation

# Initialize keyboard
keyboard = KMKKeyboard()

# ========== MATRIX CONFIGURATION ==========
# From PCB.net:
# COL0=GPIO28, COL1=GPIO29, COL2=GPIO0
# ROW0=GPIO3, ROW1=GPIO4, ROW2=GPIO2
keyboard.col_pins = (board.D12, board.D13, board.D0)       # COL0, COL1, COL2 (GPIO28, GPIO29, GPIO0)
keyboard.row_pins = (board.D2, board.D4, board.D3)         # ROW2, ROW1, ROW0 (GPIO2, GPIO4, GPIO3)
keyboard.diode_orientation = DiodeOrientation.COLUMNS

# ========== ENCODER CONFIGURATION ==========
# Encoder pins from PCB.net:
# ENC_A=GPIO26 (D10), ENC_B=GPIO27 (D11), Button=GPIO0 (D0, shares COL2)
encoder = EncoderHandler()
encoder.pins = ((board.D10, board.D11, board.D0, False),)  # A, B, Button, invert
encoder.map = (
    (KC.AUDIO_VOL_DOWN, KC.AUDIO_VOL_UP, KC.AUDIO_MUTE),  # CCW, CW, Button
)
keyboard.modules.append(encoder)

# ========== NEOPIXEL LED SETUP ==========
# LED_DATA: GPIO1 (D1)
# 8 LEDs total: D18→D9→D10→D11→D12→D13→D14→D15
pixels_extension = NeoPixel(
    pin=board.D1,           # GPIO1 = LED_DATA from PCB
    num_pixels=8,           # 8 LEDs, not 10!
    brightness=0.3,
    has_rgb_order=True,
)
keyboard.extensions.append(pixels_extension)

# ========== I2C & OLED SETUP ==========
# I2C: GPIO6 (SDA=D6), GPIO7 (SCL=D7)
i2c = busio.I2C(board.D7, board.D6)  # SCL, SDA

try:
    import displayio
    import terminalio
    from adafruit_display_text import label
    import adafruit_displayio_ssd1306
    
    displayio.release_displays()
    display_bus = displayio.I2CDisplay(i2c, device_address=0x3C)
    display = adafruit_displayio_ssd1306.SSD1306(display_bus, width=128, height=32)
    
    # Create display content
    group = displayio.Group()
    
    title = label.Label(
        terminalio.FONT,
        text="shaarav4795s",
        color=0xFFFFFF,
        x=8,
        y=5
    )
    
    subtitle = label.Label(
        terminalio.FONT,
        text="Macro Pad",
        color=0xFFFFFF,
        x=28,
        y=15
    )
    
    status = label.Label(
        terminalio.FONT,
        text="Ready",
        color=0xFFFFFF,
        x=45,
        y=25
    )
    
    group.append(title)
    group.append(subtitle)
    group.append(status)
    display.show(group)
    OLED_AVAILABLE = True
    
except Exception as e:
    print(f"OLED initialization failed: {e}")
    OLED_AVAILABLE = False

# ========== KEYMAP ==========
# Grid layout (read horizontally, row by row):
#   0    1    2     ← Row 0 (GPIO3)
#   3    4    5     ← Row 1 (GPIO4)
#   6    7    8     ← Row 2 (GPIO2)

keyboard.keymap = [
    [
        KC.F1,            KC.F2,            KC.F3,
        KC.F4,            KC.F5,            KC.F6,
        KC.F7,            KC.F8,            KC.AUDIO_MUTE,
    ]
]

# ========== LED COLORS FOR EACH KEY ==========
KEY_COLORS = [
    (255, 0, 0),      # F1 - Red
    (255, 127, 0),    # F2 - Orange
    (255, 255, 0),    # F3 - Yellow
    (0, 255, 0),      # F4 - Green
    (0, 127, 255),    # F5 - Light Blue
    (0, 0, 255),      # F6 - Blue
    (75, 0, 130),     # F7 - Indigo
    (148, 0, 211),    # F8 - Violet
    (255, 255, 255),  # MUTE - White
]

KEY_LABELS = [
    "F1", "F2", "F3",
    "F4", "F5", "F6",
    "F7", "F8", "MUTE"
]

def set_led_for_key(key_index):
    """Set LED color for key press"""
    if 0 <= key_index < len(KEY_COLORS):
        color = KEY_COLORS[key_index]
        pixels_extension.pixels.fill(color)
        pixels_extension.show()
        
        # Update OLED
        if OLED_AVAILABLE:
            status.text = KEY_LABELS[key_index]

def set_led_for_volume(direction):
    """Set LED color for encoder rotation"""
    if direction > 0:
        pixels_extension.pixels.fill((0, 255, 0))  # Green for volume up
        if OLED_AVAILABLE:
            status.text = "Vol UP"
    elif direction < 0:
        pixels_extension.pixels.fill((0, 0, 255))  # Blue for volume down
        if OLED_AVAILABLE:
            status.text = "Vol DOWN"
    pixels_extension.show()

def reset_leds():
    """Reset LEDs to idle state"""
    pixels_extension.pixels.fill((100, 50, 150))  # Soft purple
    pixels_extension.show()
    if OLED_AVAILABLE:
        status.text = "Ready"

# Startup
print("✨ shaarav4795's Macro Pad Initialized!")
print(f"Board: XIAO RP2040")
print(f"Keys: 8 + Encoder")
print(f"LEDs: 8 NeoPixels (SK6812MINI-E)")
print(f"Matrix: 3x3")
reset_leds()

if __name__ == '__main__':
    keyboard.go()

