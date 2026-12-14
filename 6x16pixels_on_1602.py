
# ADAFRUIT LIBRARIES FOR MCP2221 USED
# SEE https://learn.adafruit.com/circuitpython-libraries-on-any-computer-with-mcp2221/overview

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

# Six mixed-pattern glyphs plus one separated full-block glyph.
# The all-off state uses a normal space.
GLYPH_SLOTS = {
    0b100: 0,
    0b010: 1,
    0b001: 2,
    0b110: 3,
    0b101: 4,
    0b011: 5,
    0b111: 6,
}

EMPTY_CHAR = ord(' ')
FULL_CHAR = 6


# --------------------------------------------------
# GLYPH GENERATION
# --------------------------------------------------

def make_glyph(pattern):
    """
    Generate an 8-row, 5-column LCD glyph.

    Each logical pixel fills all five LCD columns.
    One blank LCD row separates the top, middle and bottom
    regions vertically.

    The three logical regions occupy:
      top:    rows 0-1
      middle: rows 3-4
      bottom: rows 6-7

    Bit 2 = top region
    Bit 1 = middle region
    Bit 0 = bottom region
    """

    glyph = [0b00000] * 8

    # Use all five columns: no horizontal gaps.
    pixel = 0b11111

    regions = [
        (0, 2, 0b100),  # Top: rows 0-1
        (3, 2, 0b010),  # Middle: rows 3-4
        (6, 2, 0b001),  # Bottom: rows 6-7
    ]

    for start, height, mask in regions:
        if pattern & mask:
            for row in range(start, start + height):
                glyph[row] = pixel

    return bytes(glyph)


def initialize_glyphs(lcd):
    """Create all seven custom characters."""

    for pattern, slot in GLYPH_SLOTS.items():
        lcd.create_char(slot, make_glyph(pattern))


# --------------------------------------------------
# IMAGE DISPLAY
# --------------------------------------------------

def make_random_image(rows=6, cols=16):
    """Generate a random binary image of size rows x cols."""
    return [
        "".join(random.choice("01") for _ in range(cols))
        for _ in range(rows)
    ]


def display_image(lcd, image):
    """
    Display an arbitrary 6x16 binary image.

    image:
        List of 6 strings, each containing 16
        characters ('0' or '1').

    Each group of three vertical image pixels
    is represented by one LCD character.
    """

    # Validate image dimensions
    if len(image) != 6:
        raise ValueError("Image must have exactly 6 rows")

    if any(len(row) != 16 for row in image):
        raise ValueError("Each image row must have 16 pixels")

    if any(pixel not in '01' for row in image for pixel in row):
        raise ValueError("Image must contain only 0 and 1")

    # Two LCD character rows
    for lcd_row in range(2):

        lcd.set_cursor_pos(lcd_row, 0)

        # Six logical rows become two groups of three
        for col in range(16):

            # Construct the three-bit pattern
            pattern = 0

            for region in range(3):

                image_row = lcd_row * 3 + region

                if image[image_row][col] == '1':

                    pattern |= (1 << (2 - region))

            # Select the appropriate LCD character
            if pattern == 0:
                lcd.write(EMPTY_CHAR)

            elif pattern == 0b111:
                lcd.write(FULL_CHAR)

            else:
                lcd.write(GLYPH_SLOTS[pattern])


# --------------------------------------------------
# EXAMPLE IMAGES
# --------------------------------------------------

TEST_IMAGE1 = [
    "0000011111100000",
    "0001111111110000",
    "0011111111111000",
    "0011111111111000",
    "0001111111110000",
    "0000011111100000",
]

TEST_IMAGE2 = [
    "0111101000111111",
    "0011110011111100",
    "0001000111111100",
    "0000110111011000",
    "0000110011000110",
    "0000100000000000",
]

TEST_IMAGE3 = [
    "1111111111111111",
    "1111111111111111",
    "1111111111111111",
    "1111111111111111",
    "1111111111111111",
    "1111111111111111",
]

TEST_IMAGE4 = make_random_image()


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
        # Regenerate the fourth image each loop so each cycle shows a new random pattern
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
