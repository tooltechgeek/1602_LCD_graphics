# 6x16 and 4x16 Logical Pixel Display on a 2x16 I2C Character LCD

Turn a standard **2x16 character LCD** (PCF8574 I2C backpack) into a **6x16 or 4x16 logical pixel display** with even vertical spacing between logical rows. Instead of printing text, the script maps 4 or 6 rows of `0`/`1` pixels onto custom 5x8 glyphs.

[![Big pixels on 1602](https://img.youtube.com/vi/Pb7GnehR7pc/hqdefault.jpg)](http://www.youtube.com/watch?v=Pb7GnehR7pc)

Watch the demo video: [Big pixels on 1602](http://www.youtube.com/watch?v=Pb7GnehR7pc)

## How It Works (Example for the 4 x 16 logical grid)

* **4x16 logical grid over 2x16 characters**
* Each character column (`0–15`) represents 1 logical column (`16` across).
* Each of the 2 LCD character rows handles 2 logical pixel rows (`4` down), using `(upper_bit, lower_bit)` pairs (`0` = `' '`, `1` = `'1'`).

* **Uniform 1-row vertical spacing**
* Because character LCDs have a small physical gap between the top and bottom character rows, using the same glyph set on both rows stretches the middle gap.
* `TOP_1_0_GLYPH`, `TOP_0_1_GLYPH`, and `TOP_1_1_GLYPH` place pixels on rows `1–3` and `5–7` of the top character row, while `BOT_1_0_GLYPH`, `BOT_0_1_GLYPH`, and `BOT_1_1_GLYPH` place pixels on rows `0–2` and `4–6` of the bottom character row—keeping a consistent 1-row gap across the boundary.

* **Custom character slots**
* HD44780-style character LCDs provide 8 custom CGRAM slots (`0–7`).
* This setup uses 6 slots — 3 for the top row and 3 for the bottom row—while blank cells (`(0, 0)`) use a standard space (`' '`).

* **Animation loop**
* `display_image()` validates that an image has 4 strings of 16 `'0'`/`'1'` characters and overwrites the screen without calling `lcd.clear()` between frames to reduce flicker.
* The main loop cycles through `TEST_IMAGE1`, `TEST_IMAGE2`, `TEST_IMAGE3`, and a freshly generated `make_random_image()` frame with a 2-second delay (`time.sleep(2)`).



## Quick Start for DIY Builders

* **Hardware & libraries:** Wire a 2x16 I2C character LCD (`0x27`) to I2C pins (`SCL`/`SDA`) and install CircuitPython/Blinka plus the `lcd` (`I2CPCF8574Interface`, `LCD`) library used in the script.
* **Create your own graphics:** Add any 4-row by 16-character list of `'0'` and `'1'` strings and include it in the `images` list inside the `while True:` loop.
* **Adjusting timing or randomness:** Change `time.sleep(2)` to speed up or slow down the cycle, or replace `random_image = make_random_image()` with a saved random image if you want the 4th frame to stay constant across loops.
