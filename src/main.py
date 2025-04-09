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
flag = 0

def setup_pins():
    global spi, busy, rst, dc, cs, sck, mosi
    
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

def epd_reset():
    """Software reset for the e-Paper display."""
    global rst
    rst.on()  # Set RST pin high
    time.sleep_ms(200)
    rst.off()  # Set RST pin low
    time.sleep_ms(2)
    rst.on()  # Set RST pin high
    time.sleep_ms(200)

def send_command(command):
    """Send command to the e-Paper display."""
    global dc, cs
    dc.off()  # Command mode
    cs.off()  # Select device
    spi_write_byte(command)
    cs.on()   # Deselect device

def send_data(data):
    """Send data to the e-Paper display."""
    global dc, cs
    dc.on()   # Data mode
    cs.off()  # Select device
    spi_write_byte(data)
    cs.on()   # Deselect device

def read_busy():
    """Wait until the busy pin goes LOW (idle state)."""
    global busy
    print("e-Paper busy")
    while busy.value() == 1:      # HIGH: busy, LOW: idle
        time.sleep_ms(10)
    print("e-Paper busy release")

def read_busy_legacy():
    """Alternative busy check method for older firmware."""
    global busy
    print("e-Paper busy")
    while True:
        send_command(0x71)
        time.sleep_ms(20)
        if busy.value() == 0:     # 0: idle, 1: busy
            break
    time.sleep_ms(20)
    print("e-Paper busy release")

# Display resolution
EPD_WIDTH = 400
EPD_HEIGHT = 300

def init():
    """Initialize the e-Paper display."""
    epd_reset()
    
    send_command(0x04)  # POWER_ON
    read_busy()
    
    send_command(0x00)  # PANEL_SETTING
    send_data(0x0f)     # KW-BF   KWR-AF    BWROTP 0f
    
    send_command(0x61)  # RESOLUTION_SETTING
    send_data(EPD_WIDTH & 0xff)
    send_data((EPD_WIDTH >> 8) & 0xff)
    send_data(EPD_HEIGHT & 0xff)
    send_data((EPD_HEIGHT >> 8) & 0xff)

def clear():
    """Clear the display to white."""
    buffer_size = int(EPD_WIDTH * EPD_HEIGHT / 8)
    
    send_command(0x24)  # DATA_START_TRANSMISSION_1 (Black)
    for i in range(buffer_size):
        send_data(0xFF)  # White
        
    send_command(0x26)  # DATA_START_TRANSMISSION_2 (Red)
    for i in range(buffer_size):
        send_data(0x00)  # White
    
    send_command(0x22)
    send_command(0xF7)
    send_command(0x20)
    time.sleep_ms(100)
    read_busy()

def display(black_buffer, red_buffer):
    """Display black and red buffers on the screen.
    Args:
        black_buffer: The black channel image buffer
        red_buffer: The red channel image buffer
    """
    global flag
    
    width = (EPD_WIDTH + 7) // 8  # Width in bytes (ceiling division by 8)
    height = EPD_HEIGHT
    
    if flag == 0:  # New display version
        # Black data
        send_command(0x24)
        for j in range(height):
            for i in range(width):
                send_data(black_buffer[i + j * width])
        
        # Red data
        send_command(0x26)
        for j in range(height):
            for i in range(width):
                send_data(~red_buffer[i + j * width] & 0xFF)  # Invert red data
        
        send_command(0x22)
        send_data(0xF7)
        send_command(0x20)
        read_busy()
    
    else:  # Old display version
        # Black data
        send_command(0x10)
        for j in range(height):
            for i in range(width):
                send_data(black_buffer[i + j * width])
        
        # Red data
        send_command(0x13)
        for j in range(height):
            for i in range(width):
                send_data(~red_buffer[i + j * width] & 0xFF)  # Invert red data
        
        send_command(0x12)
        time.sleep_ms(100)
        read_busy()

def sleep():
    """Put the display into deep sleep mode."""
    global flag
    if flag == 0:
        # New display version sleep
        send_command(0x10)
        send_data(0x03)
    else:
        # Old display version sleep
        send_command(0x50)
        send_data(0xf7)
        send_command(0x02)
        read_busy()
        send_command(0x07)
        send_data(0xA5)

def set_windows(x_start, y_start, x_end, y_end):
    """Set the display window area."""
    send_command(0x44)  # SET_RAM_X_ADDRESS_START_END_POSITION
    send_data((x_start >> 3) & 0xFF)
    send_data((x_end >> 3) & 0xFF)
    
    send_command(0x45)  # SET_RAM_Y_ADDRESS_START_END_POSITION
    send_data(y_start & 0xFF)
    send_data((y_start >> 8) & 0xFF)
    send_data(y_end & 0xFF)
    send_data((y_end >> 8) & 0xFF)

def set_cursor(x_start, y_start):
    """Set the cursor position."""
    send_command(0x4E)  # SET_RAM_X_ADDRESS_COUNTER
    send_data((x_start >> 3) & 0xFF)
    
    send_command(0x4F)  # SET_RAM_Y_ADDRESS_COUNTER
    send_data(y_start & 0xFF)
    send_data((y_start >> 8) & 0xFF)

def init_display():
    """Initialize the display. This will detect the display version and initialize accordingly."""
    global flag
    epd_reset()
    
    # Test display version
    deinit_spi()
    dc.off()
    spi_send_byte_soft(0x2F)
    time.sleep_ms(50)
    
    dc.on()
    version = spi_read_byte_soft()
    print(f"Display version: {hex(version)}")
    
    setup_pins()  # Reinitialize SPI
    
    if version == 0x01:
        flag = 0
        init_display_new()
    else:
        flag = 1
        init_display_old()

def init_display_old():
    """Initialize old version of the display."""
    epd_reset()
    read_busy()
    
    send_command(0x04)  # Soft reset
    read_busy()
    
    send_command(0x00)  # BorderWavefrom
    send_data(0x0F)

def init_display_new():
    """Initialize new version of the display."""
    epd_reset()
    read_busy()
    
    send_command(0x12)  # Soft reset
    read_busy()
    
    send_command(0x3C)  # BorderWavefrom
    send_data(0x05)
    
    send_command(0x18)  # Read built-in temperature sensor
    send_data(0x80)
    
    send_command(0x11)  # Data entry mode
    send_data(0x03)    # X-mode
    
    set_windows(0, 0, EPD_WIDTH-1, EPD_HEIGHT-1)
    set_cursor(0, 0)
    read_busy()

# Display resolution constants
EPD_WIDTH = 400
EPD_HEIGHT = 300

# Flag for display version (0=new, 1=old)
flag = 0

if __name__ == "__main__":
    setup_pins()                  # Configure the e-Paper display
    epd_reset()                   # Reset the display
    init_display_new()                       # Initialize the display
    clear()                       # Clear the display
    time.sleep(2)                # Wait for 2 seconds
    sleep()                      # Put the display to sleep