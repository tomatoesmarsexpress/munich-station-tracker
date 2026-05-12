from machine import Pin, I2C
import sh1106

i2c = I2C(0, sda=Pin(0), scl=Pin(1), freq=400000)
oled = sh1106.SH1106_I2C(128, 64, i2c, addr=0x3C, rotate=0)

def show_message(line1, line2=""):
    oled.fill(0)
    oled.text(line1[:16], 0, 0)
    oled.text(line2[:16], 0, 16)
    oled.show()

def show_ubahn(fz_minutes, m_minutes):
    oled.fill(0)
    oled.text("U6 Hochbrueck", 0, 0)
    if fz_minutes is None:
        oled.text("FZ -> --'", 0, 24)
    else:
        oled.text("FZ -> {:>2}'".format(fz_minutes), 0, 24)
    if m_minutes is None:
        oled.text("M  -> --'", 0, 44)
    else:
        oled.text("M  -> {:>2}'".format(m_minutes), 0, 44)
    oled.show()