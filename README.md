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

```mermaid
graph LR
    subgraph E-Paper
        BUSY[BUSY]
        RST[RST]
        DC[DC]
        CS[CS]
        CLK[CLK]
        DIN[DIN]
        GND[GND]
        VCC[VCC]
    end
    
    subgraph ESP32
        GPIO13[GPIO13]
        GPIO12[GPIO12]
        GPIO14[GPIO14]
        GPIO27[GPIO27]
        GPIO18[GPIO18]
        GPIO23[GPIO23]
        GND2[GND]
        V33[3.3V]
    end
    
    BUSY --> GPIO13
    RST --> GPIO12
    DC --> GPIO14
    CS --> GPIO27
    CLK --> GPIO18
    DIN --> GPIO23
    GND --> GND2
    VCC --> V33
```

Note 5-2: This pin (D/C#) is Data/Command control pin connecting to the MCU. When the pin is pulled HIGH, the data will be
interpreted as data. When the pin is pulled Low, the data will be interpreted as command.
Note 5-3: This pin (RES#) is reset signal input. The Reset is active Low.
Note 5-4: This pin (BUSY) is Busy state output pin. When Busy is low, the operation of chip should not be interrupted and any
commands should not be issued to the module. The driver IC will put Busy pin low when the driver IC is working such
as:
- Outputting display waveform; or
- Programming with OTP
- Communicating with digital temperature sensor