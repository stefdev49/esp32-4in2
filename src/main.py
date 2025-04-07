from machine import Pin, SPI
import time

# Pin definitions for e-Paper display
BUSY_PIN = 13
RST_PIN = 12
DC_PIN = 14
CS_PIN = 27
SCK_PIN = 18
SDI_PIN = 23

# Global variables for e-paper interface
spi = None
busy = None
rst = None
dc = None
cs = None
sck = None
mosi = None

def setup_pins():
    global spi, busy, rst, dc, cs
    
    # Initialize the SPI bus with settings matching Arduino configuration
    spi = SPI(2, baudrate=4000000, polarity=0, phase=0, firstbit=SPI.MSB,
              sck=Pin(SCK_PIN), mosi=Pin(SDI_PIN))
    
    # Initialize all the pins
    busy = Pin(BUSY_PIN, Pin.IN)      # Busy signal input
    rst = Pin(RST_PIN, Pin.OUT)       # Reset control
    dc = Pin(DC_PIN, Pin.OUT)         # Data/Command control
    cs = Pin(CS_PIN, Pin.OUT)         # Chip select
    sck = Pin(SCK_PIN, Pin.OUT)       # SPI clock
    mosi = Pin(SDI_PIN, Pin.OUT)      # SPI data input
    
    # Set initial pin states
    cs.on()                           # Disable chip select
    dc.on()                           # Default to data mode
    rst.on()                          # No reset

def spi_write_byte(data):
    """Write a single byte to the SPI bus."""
    spi.write(bytes([data]))

def spi_write_bytes(data, length=None):
    """Write multiple bytes to the SPI bus."""
    if length is None:
        length = len(data)
    spi.write(bytes(data[:length]))

def spi_send_byte_soft(data):
    """Software SPI implementation to send a byte."""
    cs.off()  # Active low
    for i in range(8):
        if (data & 0x80):
            mosi.on()
        else:
            mosi.off()
        data <<= 1
        sck.on()
        sck.off()
    cs.on()

def spi_read_byte_soft():
    """Software SPI implementation to read a byte."""
    data = 0
    cs.off()  # Active low
    for i in range(8):
        data <<= 1
        if mosi.value():
            data |= 0x01
        sck.on()
        sck.off()
    cs.on()
    Pin(SDI_PIN, Pin.OUT)  # Restore MOSI to output mode
    return data

def set_gpio_mode(pin_number, mode):
    """Set GPIO pin mode (INPUT or OUTPUT)."""
    pin = Pin(pin_number, Pin.IN if mode == 0 else Pin.OUT)
    return pin

def deinit_spi():
    """Deinitialize SPI and configure pins for software SPI."""
    global spi
    if spi:
        spi.deinit()
        spi = None
    Pin(SCK_PIN, Pin.OUT)
    Pin(SDI_PIN, Pin.OUT)

setup_pins()                       # Configure the e-Paper display

