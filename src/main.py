from epaper import EPaper, EPD_WIDTH_BYTES, EPD_HEIGHT
from draw_utils import draw_line, print_text, print_text_scaled, draw_frame
from time import sleep

def black_and_white_demo(epd):
    print("init()")
    epd.init()
    print("clear()")
    epd.clear()
    
    # Create image buffers
    gray = bytearray(EPD_WIDTH_BYTES * EPD_HEIGHT)
    black = bytearray(EPD_WIDTH_BYTES * EPD_HEIGHT)
    
    # Initialize buffers to white
    for i in range(EPD_WIDTH_BYTES * EPD_HEIGHT):
        gray[i] = 0xFF
        black[i] = 0xFF

    # Draw frame and test pattern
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
    
    # Draw diagonal line
    draw_line(0, 0, 399, 299, gray, black, color=0)  # Draw black line
    
    # Print test text
    print_text_scaled("BLACK and WHITE demo", 16, 64, 2, gray, black, 0)
    
    # Display the image
    print("display()")
    epd.display(black, True)
    # Partial update
    print("partial_display()")
    width=64
    height=48
    bytes_width = width // 8
    partial = bytearray(height * bytes_width)
    for y in range(0, height):
        for x in range(0, bytes_width):
            if y % 8 < 4:
                partial[x + y * bytes_width] = 0x0F
            else:
                partial[x + y * bytes_width] = 0xF0
    
    print("partial display")
    epd.display_window(partial, None, 0, 0, width, height)
    sleep(1)
    epd.display_window(partial, None, 64, 48, width, height)
    sleep(1)
    sleep(3)

def four_gray_demo(epd):
    print("init_4gray()");
    epd.init_4gray()
    # Create image buffers
    gray = bytearray(EPD_WIDTH_BYTES * EPD_HEIGHT)
    black = bytearray(EPD_WIDTH_BYTES * EPD_HEIGHT)
    # Initialize buffers to white
    for i in range(EPD_WIDTH_BYTES * EPD_HEIGHT):
        gray[i] = 0xFF
        black[i] = 0xFF
    # Draw frame and test pattern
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
    # Draw diagonal line
    draw_line(0, 0, 399, 299, gray, black, color=1)  # Draw gray line
    # Print test text
    print_text_scaled("4", 32, 64, 2, gray, black, 0)
    print_text_scaled("GRAY", 32, 80, 2, gray, black, 1)
    print_text_scaled("DEMO", 32, 96, 2, gray, black, 2)

    # Display the image
    print("display_4gray()")
    epd.display_4gray(black, gray)
    sleep(2)

    # Partial update
    print("partial_display_4gray()")
    width=64
    height=48
    bytes_width = width // 8
    partial_black = bytearray(height * bytes_width)
    for y in range(0, height):
        for x in range(0, bytes_width):
            if y % 8 < 4:
                partial_black[x + y * bytes_width] = 0x0F
            else:
                partial_black[x + y * bytes_width] = 0xF0
    partial_gray = bytearray(height * bytes_width)
    for y in range(0, height):
        for x in range(0, bytes_width):
            if x %2 == 0:
                partial_gray[x + y * bytes_width] = 0x00
            else:
                partial_gray[x + y * bytes_width] = 0xFF

    print("partial display")
    epd.display_window(partial_black, partial_gray, 0, 0, width, height)
    sleep(1)
    epd.display_window(partial_black, partial_gray, 256, 192, width, height)
    sleep(1)

if __name__ == "__main__":
    # Initialize display
    epd = EPaper()

    black_and_white_demo(epd)
    four_gray_demo(epd)

    print("sleep()")
    epd.sleep()