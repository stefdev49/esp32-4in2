from epaper import EPaper, EPD_WIDTH_BYTES, EPD_HEIGHT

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
    # Initialize display
    epd = EPaper()
    print("init()")
    epd.init()
    print("clear()")
    epd.clear()
    print("init_4gray()")
    
    # Create image buffers
    gray = bytearray(EPD_WIDTH_BYTES * EPD_HEIGHT)
    black = bytearray(EPD_WIDTH_BYTES * EPD_HEIGHT)
    epd.init_4gray()
    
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
        
    # Display the image
    print("display_4gray_new()")
    epd.display_4gray_new(gray, black)
    
    # Put display to sleep
    print("sleep()")
    epd.sleep()