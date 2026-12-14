#ADAFRUIT LIBRARIES FOR MCP2221 USED
#https://learn.adafruit.com/circuitpython-libraries-on-any-computer-with-mcp2221/overview

import random
import time
import board
import busio

# USES CIRCUIT PYTHON LCD LIBRARY FROM https://github.com/dhalbert/CircuitPython_LCD

from lcd.lcd import LCD, CursorMode
from lcd.i2c_pcf8574_interface import I2CPCF8574Interface


# --------------------------------------------------
# LCD CONFIGURATION
# --------------------------------------------------

LCD_ADDR = 0x27
ROWS = 2
COLS = 16
LOGICAL_ROWS = 4
LOGICAL_COLS = 16

TOP_1_0_GLYPH = bytes([
    0b00000,
    0b11111,
    0b11111,
    0b11111,
    0b00000,
    0b00000,
    0b00000,
    0b00000,
])

TOP_0_1_GLYPH = bytes([
    0b00000,
    0b00000,
    0b00000,
    0b00000,
    0b00000,
    0b11111,
    0b11111,
    0b11111,
])

TOP_1_1_GLYPH = bytes([
    0b00000,
    0b11111,
    0b11111,
    0b11111,
    0b00000,
    0b11111,
    0b11111,
    0b11111,
])

BOT_1_0_GLYPH = bytes([
    0b11111,
    0b11111,
    0b11111,
    0b00000,
    0b00000,
    0b00000,
    0b00000,
    0b00000,
])

BOT_0_1_GLYPH = bytes([
    0b00000,
    0b00000,
    0b00000,
    0b00000,
    0b11111,
    0b11111,
    0b11111,
    0b00000,
])

BOT_1_1_GLYPH = bytes([
    0b11111,
    0b11111,
    0b11111,
    0b00000,
    0b11111,
    0b11111,
    0b11111,
    0b00000,
])

# Map (upper_bit, lower_bit) -> CGRAM slot
TOP_GLYPHS = {
    (1, 0): (0, TOP_1_0_GLYPH),
    (0, 1): (1, TOP_0_1_GLYPH),
    (1, 1): (2, TOP_1_1_GLYPH),
}

BOT_GLYPHS = {
    (1, 0): (3, BOT_1_0_GLYPH),
    (0, 1): (4, BOT_0_1_GLYPH),
    (1, 1): (5, BOT_1_1_GLYPH),
}

EMPTY_CHAR = ord(' ')


# --------------------------------------------------
# GLYPH INITIALIZATION
# --------------------------------------------------

def initialize_glyphs(lcd):
    """Create custom characters for both top and bottom LCD rows."""
    for slot, glyph in TOP_GLYPHS.values():
        lcd.create_char(slot, glyph)

    for slot, glyph in BOT_GLYPHS.values():
        lcd.create_char(slot, glyph)


# --------------------------------------------------
# IMAGE DISPLAY
# --------------------------------------------------

def make_random_image(rows=LOGICAL_ROWS, cols=LOGICAL_COLS):
    """Generate a random binary image of size rows x cols."""
    return [
        "".join(random.choice("01") for _ in range(cols))
        for _ in range(rows)
    ]


def display_image(lcd, image):
    """
    Display a 4x16 binary image across a 2x16 character LCD.

    image:
        List of 4 strings, each containing 16
        characters ('0' or '1').
    """
    if len(image) != LOGICAL_ROWS:
        raise ValueError(f"Image must have exactly {LOGICAL_ROWS} rows")

    if any(len(row) != LOGICAL_COLS for row in image):
        raise ValueError(f"Each image row must have {LOGICAL_COLS} pixels")

    if any(pixel not in '01' for row in image for pixel in row):
        raise ValueError("Image must contain only 0 and 1")

    for lcd_row in range(ROWS):
        lcd.set_cursor_pos(lcd_row, 0)
        glyph_map = TOP_GLYPHS if lcd_row == 0 else BOT_GLYPHS

        for col in range(COLS):
            upper_bit = 1 if image[lcd_row * 2][col] == '1' else 0
            lower_bit = 1 if image[lcd_row * 2 + 1][col] == '1' else 0

            if upper_bit == 0 and lower_bit == 0:
                lcd.write(EMPTY_CHAR)
            else:
                slot, _ = glyph_map[(upper_bit, lower_bit)]
                lcd.write(slot)


# --------------------------------------------------
# TEST IMAGES (4 x 16)
# --------------------------------------------------

TEST_IMAGE1 = [
    "0000011111100000",
    "0001111111110000",
    "0001111111110000",
    "0000011111100000",
]

TEST_IMAGE2 = [
    "0111101000111111",
    "0011110011111100",
    "0000110111011000",
    "0000100000000000",
]

TEST_IMAGE3 = [
    "1111111111111111",
    "1111111111111111",
    "1111111111111111",
    "1111111111111111",
]


# --------------------------------------------------
# MAIN PROGRAM
# --------------------------------------------------

i2c = busio.I2C(board.SCL, board.SDA)
interface = I2CPCF8574Interface(i2c, LCD_ADDR)
lcd = LCD(
    interface,
    num_rows=ROWS,
    num_cols=COLS
)

try:
    lcd.clear()
    initialize_glyphs(lcd)

    while True:
        random_image = make_random_image()
        images = [TEST_IMAGE1, TEST_IMAGE2, TEST_IMAGE3, random_image]

        for image in images:
            display_image(lcd, image)
            time.sleep(2)

except KeyboardInterrupt:
    pass

finally:
    lcd.clear()
    lcd.set_cursor_mode(CursorMode.HIDE)
    interface.backlight = False