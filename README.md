# WAVESHRE 4.2 e-paper with ESP-WROOM-32

## WIRING

e-paper pins:

| e-Paper Pin | Function | ESP32 GPIO |
|------------|----------|------------|
| BUSY | Busy state output | GPIO13 |
| RST | Reset signal input | GPIO12 |
| DC | Data/Command control | GPIO14 |
| CS | Chip select | GPIO27 |
| CLK | Serial clock input | GPIO18 |
| DIN | Serial data input | GPIO23 |
| GND | Ground | GND |
| VCC | Power supply (3.3V) | 3.3V |

![schematic](docs/images/circuit.png)

## TOOLS// ...existing code...

### Deploy Script Usage

The `deploy.sh` script automates the process of deploying code to the ESP32:

```bash
./deploy.sh src/file.py
```

The script will:
1. Connect to the ESP32
2. Copy all necessary files to the device
3. Execute the specified file or main.py if no file is specified

### Image Conversion

The `tools/to_gray.sh` script converts images to the correct format for the e-paper display:

```bash
./tools/to_gray.sh input_image.jpg
```

Features:
- Converts images to 2-bit grayscale (4 levels)
- Outputs 2 raw binary files suitable for gray and black data

Example:
```bash
./tools/to_gray.sh images/photo.png
# Creates: images/photo.gray
```

