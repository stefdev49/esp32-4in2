from epaper import EPaper, EPD_WIDTH, EPD_HEIGHT, EPD_WIDTH_BYTES
from draw_utils import draw_line, load_raw_image, print_text_scaled, draw_frame

if __name__ == "__main__":
    # Initialize display in 4 gray mode
    epd = EPaper()
    epd.reset()

    epd.init_4gray()

    # Create image buffers
    gray = bytearray(EPD_WIDTH_BYTES * EPD_HEIGHT)
    black = bytearray(EPD_WIDTH_BYTES * EPD_HEIGHT)
    for i in range(EPD_WIDTH_BYTES * EPD_HEIGHT):
        gray[i] = 0xFF
        black[i] = 0xFF

    # Draw a frame
    draw_line(0, 0, EPD_WIDTH-1, 0, gray, black, 0)
    draw_line(0, 1, EPD_WIDTH-1, 1, gray, black, 0)
    draw_line(0, 0, 0, EPD_HEIGHT-1, gray, black, 0)
    draw_line(1, 0, 1, EPD_HEIGHT-1, gray, black, 0)
    draw_line(EPD_WIDTH-1, 0, EPD_WIDTH-1, EPD_HEIGHT-1, gray, black, 0)
    draw_line(EPD_WIDTH-2, 0, EPD_WIDTH-2, EPD_HEIGHT-1, gray, black, 0)
    draw_line(0, EPD_HEIGHT-1, EPD_WIDTH-1, EPD_HEIGHT-1, gray, black, 0)
    draw_line(0, EPD_HEIGHT-2, EPD_WIDTH-1, EPD_HEIGHT-2, gray, black, 0)
    
    # Draw text
    print_text_scaled("Waveshare 4.2in e-paper", 12, 54, 2, gray, black, 0)
    print_text_scaled("4 gray level mode", 60, 74, 2, gray, black, 2)
    print_text_scaled("in micropython on ESP32", 12, 94, 2, gray, black, 1)

    # Draw 16 pixels wide ribbons with different gray levels
    width = 16
    for i in range(4):
        start_x= EPD_WIDTH-2 - (i+1) * width
        end_y = EPD_HEIGHT-2 - (i+1) * width
        for w in range(16):
            draw_line(start_x + w, EPD_HEIGHT-2, EPD_WIDTH-2, end_y + w, gray, black, 3-i)

    # load raw image
    load_raw_image(gray, 100, 140, EPD_WIDTH_BYTES, "output_plane0.raw", 200, 113)
    load_raw_image(black, 100, 140, EPD_WIDTH_BYTES, "output_plane1.raw", 200, 113)

    # display result
    epd.display_4gray(black, gray)

    print("sleep()")
    epd.sleep()