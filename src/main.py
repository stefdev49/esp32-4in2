from machine import Pin, SPI
from time import sleep_ms

# Pin definitions for e-Paper display
BUSY_PIN = 13
RST_PIN = 12
DC_PIN = 14
CS_PIN = 27
SCK_PIN = 18
SDI_PIN = 23

# Global flag to switch between hardware and software SPI
USE_HARDWARE_SPI = True  # Set to False to use software SPI

# Global variables for e-paper interface
spi = None
busy = None
rst = None
dc = None
cs = None
sck = None
mosi = None
flag = 0

# Display resolution constants
EPD_WIDTH = 400
EPD_HEIGHT = 300
EPD_WIDTH_BYTES = EPD_WIDTH // 8  # Width in bytes (400/8 = 50)

# Flag for display version (0=new, 1=old)
flag = 0

# Look-up table for 4-gray display mode
LUT_ALL = bytes([
0x01,	0x0A,	0x1B,	0x0F,	0x03,	0x01,	0x01,	
0x05,	0x0A,	0x01,	0x0A,	0x01,	0x01,	0x01,	
0x05,	0x08,	0x03,	0x02,	0x04,	0x01,	0x01,	
0x01,	0x04,	0x04,	0x02,	0x00,	0x01,	0x01,	
0x01,	0x00,	0x00,	0x00,	0x00,	0x01,	0x01,	
0x01,	0x00,	0x00,	0x00,	0x00,	0x01,	0x01,	
0x01,	0x0A,	0x1B,	0x0F,	0x03,	0x01,	0x01,	
0x05,	0x4A,	0x01,	0x8A,	0x01,	0x01,	0x01,	
0x05,	0x48,	0x03,	0x82,	0x84,	0x01,	0x01,	
0x01,	0x84,	0x84,	0x82,	0x00,	0x01,	0x01,	
0x01,	0x00,	0x00,	0x00,	0x00,	0x01,	0x01,	
0x01,	0x00,	0x00,	0x00,	0x00,	0x01,	0x01,	
0x01,	0x0A,	0x1B,	0x8F,	0x03,	0x01,	0x01,	
0x05,	0x4A,	0x01,	0x8A,	0x01,	0x01,	0x01,	
0x05,	0x48,	0x83,	0x82,	0x04,	0x01,	0x01,	
0x01,	0x04,	0x04,	0x02,	0x00,	0x01,	0x01,	
0x01,	0x00,	0x00,	0x00,	0x00,	0x01,	0x01,	
0x01,	0x00,	0x00,	0x00,	0x00,	0x01,	0x01,	
0x01,	0x8A,	0x1B,	0x8F,	0x03,	0x01,	0x01,	
0x05,	0x4A,	0x01,	0x8A,	0x01,	0x01,	0x01,	
0x05,	0x48,	0x83,	0x02,	0x04,	0x01,	0x01,	
0x01,	0x04,	0x04,	0x02,	0x00,	0x01,	0x01,	
0x01,	0x00,	0x00,	0x00,	0x00,	0x01,	0x01,	
0x01,	0x00,	0x00,	0x00,	0x00,	0x01,	0x01,	
0x01,	0x8A,	0x9B,	0x8F,	0x03,	0x01,	0x01,	
0x05,	0x4A,	0x01,	0x8A,	0x01,	0x01,	0x01,	
0x05,	0x48,	0x03,	0x42,	0x04,	0x01,	0x01,	
0x01,	0x04,	0x04,	0x42,	0x00,	0x01,	0x01,	
0x01,	0x00,	0x00,	0x00,	0x00,	0x01,	0x01,	
0x01,	0x00,	0x00,	0x00,	0x00,	0x01,	0x01,	
0x00,	0x00,	0x00,	0x00,	0x00,	0x00,	0x00,	
0x00,	0x00,	0x00,	0x00,	0x00,	0x00,	0x00,	
0x02,	0x00,	0x00,	0x07,	0x17,	0x41,	0xA8,	
0x32,	0x30
])

def setup_pins():
    global spi, busy, rst, dc, cs, sck, mosi
    
    if USE_HARDWARE_SPI:
        # Initialize the SPI bus with settings matching Arduino configuration
        spi = SPI(1, baudrate=4000000, polarity=0, phase=0, firstbit=SPI.MSB,
                  sck=Pin(SCK_PIN), mosi=Pin(SDI_PIN))
    else:
        # Initialize pins for software SPI
        spi = None
        sck = Pin(SCK_PIN, Pin.OUT)
        mosi = Pin(SDI_PIN, Pin.OUT)
    
    # Initialize all the pins
    busy = Pin(BUSY_PIN, Pin.IN)      # Busy signal input
    rst = Pin(RST_PIN, Pin.OUT)       # Reset control
    dc = Pin(DC_PIN, Pin.OUT)         # Data/Command control
    cs = Pin(CS_PIN, Pin.OUT)         # Chip select
    
    # Set initial pin states
    cs.on()                           # Disable chip select
    dc.on()                           # Default to data mode
    rst.on()                          # No reset

def spi_write_byte(data):
    """Write a single byte to the SPI bus."""
    if USE_HARDWARE_SPI:
        spi.write(bytes([data]))
    else:
        spi_send_byte_soft(data)

def spi_write_bytes(data, length=None):
    """Write multiple bytes to the SPI bus."""
    if USE_HARDWARE_SPI:
        spi.write(data)
    else:
        if length is None:
            length = len(data)
        for i in range(length):
            spi_send_byte_soft(data)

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

def reset():
    """Software reset for the e-Paper display."""
    rst.on()  # Set RST pin high
    sleep_ms(100)  # 100ms delay
    rst.off()  # Set RST pin low
    sleep_ms(2)  # 2ms delay
    rst.on()  # Set RST pin high
    sleep_ms(100)  # 100ms delay

@micropython.native
def send_command(command):
    """Send command to the e-Paper display."""
    dc.off()  # Command mode (DC pin low)
    cs.off()  # Select device (CS pin low)
    spi_write_byte(command)
    cs.on()   # Deselect device (CS pin high)

@micropython.native
def send_data(data):
    """Send data to the e-Paper display."""
    dc.on()   # Data mode (DC pin high)
    cs.off()  # Select device (CS pin low)
    spi_write_byte(data)
    cs.on()   # Deselect device (CS pin high)

@micropython.native
def send_data_bytes(data, length=None):
    """Send multiple bytes of data to the e-Paper display."""
    dc.on()   # Data mode (DC pin high)
    cs.off()  # Select device (CS pin low)
    if USE_HARDWARE_SPI:
        spi_write_bytes(data)
    else:
        if length is None:
            length = len(data)
        for i in range(length):
            spi_send_byte_soft(data[i])
    cs.on()   # Deselect device (CS pin high)

@micropython.native
def read_busy():
    """Wait until the busy pin goes LOW (idle state)."""
    print("e-Paper busy")
    while busy.value() == 1:      # HIGH: busy, LOW: idle
        sleep_ms(10)
    print("e-Paper busy release")

@micropython.native
def turn_on_display():
    """Turn on the display with normal mode."""
    send_command(0x22)
    send_data(0xF7)
    send_command(0x20)
    read_busy()

def turn_on_display_fast():
    """Turn on the display with fast mode."""
    send_command(0x22)
    send_data(0xC7)
    send_command(0x20)
    read_busy()

def turn_on_display_partial():
    """Turn on the display for partial refresh."""
    send_command(0x22)
    send_data(0xFF)
    send_command(0x20)
    read_busy()

@micropython.native
def turn_on_display_4gray():
    """Turn on the display in 4 gray scale mode."""
    send_command(0x22)
    send_data(0xCF)  # CF
    send_command(0x20)
    read_busy()

@micropython.native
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

@micropython.native
def set_cursor(x_start, y_start):
    """Set the cursor position."""
    send_command(0x4E)  # SET_RAM_X_ADDRESS_COUNTER
    send_data((x_start >> 3) & 0xFF)
    
    send_command(0x4F)  # SET_RAM_Y_ADDRESS_COUNTER
    send_data(y_start & 0xFF)
    send_data((y_start >> 8) & 0xFF)

@micropython.native
def load_4gray_lut():
    """Load the 4-gray Look-Up Table."""
    # WS byte 0~152
    send_command(0x32)
    for i in range(227):
        send_data(LUT_ALL[i])
    
    # WS byte 153 - Option for LUT end
    send_command(0x3F)
    send_data(LUT_ALL[227])
    
    # WS byte 154 - Gate level
    send_command(0x03)
    send_data(LUT_ALL[228])  # VGH
    
    # WS bytes 155~157 - Source level
    send_command(0x04)
    send_data(LUT_ALL[229])  # VSH1
    send_data(LUT_ALL[230])  # VSH2
    send_data(LUT_ALL[231])  # VSL
    
    # WS byte 158 - VCOM level
    send_command(0x2C)
    send_data(LUT_ALL[232])  # VCOM

@micropython.native
def init():
    """Initialize the e-Paper display."""
    reset()
    read_busy()
    send_command(0x12)   # soft reset
    read_busy()
    
    send_command(0x21)   # Display update control
    send_data(0x40)
    send_data(0x00)

    send_command(0x3C)   # BorderWavefrom
    send_data(0x05)
    
    send_command(0x11)   # data entry mode
    send_data(0x03)      # X-mode
    
    set_windows(0, 0, EPD_WIDTH-1, EPD_HEIGHT-1)
    set_cursor(0, 0)
    read_busy()

def init_fast(mode):
    """Initialize the display in fast mode.
    Args:
        mode: Speed mode - 0 for 1.5s refresh, 1 for 1s refresh
    """
    reset()
    read_busy()
    send_command(0x12)   # soft reset
    read_busy()

    send_command(0x21)
    send_data(0x40)
    send_data(0x00)

    send_command(0x3C)
    send_data(0x05)

    if mode == 0:  # 1.5s
        send_command(0x1A)
        send_data(0x6E)
    else:  # 1.0s
        send_command(0x1A)
        send_data(0x5A)

    send_command(0x22)   # Load temperature value
    send_data(0x91)
    send_command(0x20)
    read_busy()

    send_command(0x11)   # data entry mode
    send_data(0x03)      # X-mode
    
    set_windows(0, 0, EPD_WIDTH-1, EPD_HEIGHT-1)
    set_cursor(0, 0)
    read_busy()

@micropython.native
def init_4gray():
    """Initialize the display in 4-gray mode."""
    reset()
    
    send_command(0x12)   # soft reset
    read_busy()

    send_command(0x21)
    send_data(0x00)
    send_data(0x00)

    send_command(0x3C)   # BorderWavefrom
    send_data(0x03)

    send_command(0x0C)   # BTST
    send_data(0x8B)
    send_data(0x9C)
    send_data(0xA4)
    send_data(0x0F)

    # send_command(0x01)    
    # send_data(0x2B) 
    # send_data(0x01) 
    # send_data(0x00)

    load_4gray_lut()     # Load 4-gray look-up table

    send_command(0x11)   # data entry mode
    send_data(0x03)      # X-mode
    
    set_windows(0, 0, EPD_WIDTH-1, EPD_HEIGHT-1)
    set_cursor(0, 0)
    read_busy()

@micropython.native
def clear():
    """Clear the display screen to white."""
    width = EPD_WIDTH_BYTES
    height = EPD_HEIGHT
    line = bytearray(width)
    for i in range(width):
        line[i] = 0xFF

    send_command(0x24)
    for j in range(height):
        send_data_bytes(line)

    send_command(0x26)
    for j in range(height):
        send_data_bytes(line)
            
    turn_on_display()

def display(image):
    """Display a black and white image.
    Args:
        image: Buffer containing the image data
    """
    width = EPD_WIDTH_BYTES
    height = EPD_HEIGHT

    send_command(0x24)
    for j in range(height):
        for i in range(width):
            send_data(image[i + j * width])

    send_command(0x26)
    for j in range(height):
        for i in range(width):
            send_data(image[i + j * width])
            
    turn_on_display()

def display_new(image):
    """Display a black and white image.
    Args:
        image: Buffer containing the image data
    """
    width = EPD_WIDTH_BYTES
    height = EPD_HEIGHT

    send_command(0x24)
    send_data_bytes(image, width * EPD_HEIGHT)

    send_command(0x26)
    send_data_bytes(image, width * EPD_HEIGHT)
            
    turn_on_display()

def display_4gray_new(gray, black):
    """Display a 4 gray levels image
    Args:
        black: most significant darkness
        gray: least significant darkness
    Levels are inverted :
    | gray | black | color      |
    | 0xFF | 0xFF  | white      |
    | 0x00 | 0xFF  | light gray |
    | 0xFF | 0x00  | dark gray  |
    | 0x00 | 0x00  | black      |
    """
    send_command(0x24)
    send_data_bytes(gray, EPD_WIDTH_BYTES * EPD_HEIGHT)

    send_command(0x26)
    send_data_bytes(black, EPD_WIDTH_BYTES * EPD_HEIGHT)
            
    turn_on_display_4gray()

def display_fast(image):
    """Display an image using fast refresh mode.
    Args:
        image: Buffer containing the image data
    """
    width = EPD_WIDTH_BYTES
    height = EPD_HEIGHT

    send_command(0x24)
    for j in range(height):
        for i in range(width):
            send_data(image[i + j * width])

    send_command(0x26)
    for j in range(height):
        for i in range(width):
            send_data(image[i + j * width])
            
    turn_on_display_fast()

def display_4gray(image):
    """Display a 4-level grayscale image.
    Args:
        image: Buffer containing the 4-gray image data
    """
    send_command(0x24)
    for m in range(EPD_HEIGHT):
        for i in range(EPD_WIDTH_BYTES):
            temp3 = 0
            for j in range(2):
                temp1 = image[(m * EPD_WIDTH_BYTES + i) * 2 + j]
                for k in range(2):
                    temp2 = temp1 & 0xC0
                    if temp2 == 0xC0:
                        temp3 |= 0x01  # white
                    elif temp2 == 0x00:
                        temp3 |= 0x00  # black
                    elif temp2 == 0x80:
                        temp3 |= 0x00  # gray1
                    else:  # 0x40
                        temp3 |= 0x01  # gray2
                    temp3 <<= 1
                    
                    temp1 <<= 2
                    temp2 = temp1 & 0xC0
                    if temp2 == 0xC0:
                        temp3 |= 0x01  # white
                    elif temp2 == 0x00:
                        temp3 |= 0x00  # black
                    elif temp2 == 0x80:
                        temp3 |= 0x00  # gray1
                    else:  # 0x40
                        temp3 |= 0x01  # gray2
                    if j != 1 or k != 1:
                        temp3 <<= 1
                    
                    temp1 <<= 2
            send_data(temp3)

    send_command(0x26)
    for m in range(EPD_HEIGHT):
        for i in range(EPD_WIDTH_BYTES):
            temp3 = 0
            for j in range(2):
                temp1 = image[(m * EPD_WIDTH_BYTES + i) * 2 + j]
                for k in range(2):
                    temp2 = temp1 & 0xC0
                    if temp2 == 0xC0:
                        temp3 |= 0x01  # white
                    elif temp2 == 0x00:
                        temp3 |= 0x00  # black
                    elif temp2 == 0x80:
                        temp3 |= 0x01  # gray1
                    else:  # 0x40
                        temp3 |= 0x00  # gray2
                    temp3 <<= 1
                    
                    temp1 <<= 2
                    temp2 = temp1 & 0xC0
                    if temp2 == 0xC0:
                        temp3 |= 0x01  # white
                    elif temp2 == 0x00:
                        temp3 |= 0x00  # black
                    elif temp2 == 0x80:
                        temp3 |= 0x01  # gray1
                    else:  # 0x40
                        temp3 |= 0x00  # gray2
                    if j != 1 or k != 1:
                        temp3 <<= 1
                    
                    temp1 <<= 2
            send_data(temp3)
            
    turn_on_display_4gray()

def display_partial(image, x_start, y_start, x_end, y_end):
    """Display partial update in the specified window.
    Args:
        image: Buffer containing the partial update data
        x_start, y_start: Starting coordinates
        x_end, y_end: Ending coordinates
    """
    if ((x_start % 8 + x_end % 8 == 8 and x_start % 8 > x_end % 8) or 
        x_start % 8 + x_end % 8 == 0 or (x_end - x_start) % 8 == 0):
        x_start = x_start // 8
        x_end = x_end // 8
    else:
        x_start = x_start // 8
        x_end = x_end // 8 + 1 if x_end % 8 else x_end // 8

    width = x_end - x_start
    image_counter = width * (y_end - y_start)

    x_end -= 1
    y_end -= 1

    send_command(0x21)
    send_data(0x00)
    send_data(0x00)

    send_command(0x3C)
    send_data(0x80)

    send_command(0x11)  # data entry mode
    send_data(0x03)     # x increment

    send_command(0x44)  # set RAM x address
    send_data(x_start & 0xFF)
    send_data(x_end & 0xFF)
    
    send_command(0x45)  # set RAM y address
    send_data(y_start & 0xFF)
    send_data((y_start >> 8) & 0x01)
    send_data(y_end & 0xFF)
    send_data((y_end >> 8) & 0x01)

    send_command(0x4E)  # set RAM x counter
    send_data(x_start & 0xFF)
    
    send_command(0x4F)  # set RAM y counter
    send_data(y_start & 0xFF)
    send_data((y_start >> 8) & 0x01)

    read_busy()

    send_command(0x24)
    for j in range(image_counter):
        send_data(image[j])
        
    turn_on_display_partial()

def sleep():
    """Put display into deep sleep mode."""
    send_command(0x10)  # Deep sleep
    send_data(0x01)
    sleep_ms(200)

def draw_frame(image_data):
    """Draw a frame border on the display.
    Args:
        image_data: Buffer to draw the frame into
    Returns:
        Modified image_data with frame drawn
    """
    # clear buffer
    for i in range(0, EPD_WIDTH_BYTES * EPD_HEIGHT):
        image_data[i] = 0xFF
    # Draw first column
    for i in range(0, EPD_WIDTH_BYTES * EPD_HEIGHT, EPD_WIDTH_BYTES):
        image_data[i] = 0x7F
    # Draw last column
    for i in range(EPD_WIDTH_BYTES - 1, EPD_WIDTH_BYTES * EPD_HEIGHT, EPD_WIDTH_BYTES):
        image_data[i] = 0xFE
    # Draw first row
    for i in range(EPD_WIDTH_BYTES):
        image_data[i] = 0x00
    # Draw last row
    for i in range(EPD_WIDTH_BYTES * (EPD_HEIGHT - 1), EPD_WIDTH_BYTES * EPD_HEIGHT):
        image_data[i] = 0x00
        
    return image_data

if __name__ == "__main__":
    setup_pins()                  # Configure the e-Paper display
    print("init()")
    init()
    print("clear()")
    clear()
    print("init_4gray()")
    # Example image data (black and white)
    gray = bytearray(EPD_WIDTH_BYTES * EPD_HEIGHT)  # Dummy image data
    black = bytearray(EPD_WIDTH_BYTES * EPD_HEIGHT)  # Dummy image data
    init_4gray()
    for i in range(EPD_WIDTH_BYTES * EPD_HEIGHT):
        gray[i] = 0xFF
        black[i] = 0xFF
    # gray black
    # 0xFF 0xFF -> white
    # 0x00 0xFF -> light gray
    # 0xFF 0x00 -> dark gray
    # 0x00 0x00 -> black
    black = draw_frame(black)
    for y in range(0, EPD_HEIGHT):
        # 0x00 0x00 -> black
        gray[y * EPD_WIDTH_BYTES] = 0x00
        black[y * EPD_WIDTH_BYTES] = 0x00
        # 0x00 0xFF -> dark gray
        gray[y * EPD_WIDTH_BYTES+1] = 0xFF
        black[y * EPD_WIDTH_BYTES+1] = 0x00
        # 0xFF 0x00 -> light gray
        gray[y * EPD_WIDTH_BYTES+2] = 0x00
        black[y * EPD_WIDTH_BYTES+2] = 0xFF
    # Draw frame and display it
    print("display_4gray_new()")
    display_4gray_new(gray, black)          # Display the image
    # print("clear()")
    # clear()
    print("sleep()")
    sleep()                     # Put the display to sleep