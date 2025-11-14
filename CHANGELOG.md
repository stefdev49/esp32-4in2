# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.0.0] - 2025-04-27

### Added
- Initial release of ESP32 4.2" e-Paper display driver for MicroPython
- Full e-Paper display driver (`epaper.py`) with support for:
  - Black and white display mode
  - 4-level grayscale display mode
  - Partial refresh capability
  - Fast refresh mode
  - Hardware and software SPI support
  - Deep sleep mode for power saving
- Comprehensive drawing utilities (`draw_utils.py`):
  - Line drawing using Bresenham's algorithm
  - Text rendering with 8x8 bitmap font
  - Scaled text rendering
  - Frame/border drawing
  - Raw image loading from binary files
- 8x8 bitmap font library (`font8x8.py`) for text rendering
- Demo applications:
  - `main.py`: Demonstrates black/white and 4-gray modes with text and graphics
  - `showcase.py`: Advanced demo with image loading and multiple grayscale effects
- Development tools:
  - `deploy.sh`: Smart deployment script with MD5-based change detection
  - `tools/to_gray.sh`: Image conversion tool for 4-level grayscale e-Paper format
- Complete documentation:
  - Wiring diagram and pin configuration
  - Hardware datasheets (UC8176 controller, display specifications)
  - Circuit schematics and reference images
  - Comprehensive README with usage examples
- Pre-converted sample images (MicroPython logo)

### Technical Details
- Display resolution: 400x300 pixels
- Supports Waveshare 4.2" e-Paper V2
- UC8176 display controller
- Pin configuration optimized for ESP-WROOM-32
- Native MicroPython decorators for performance optimization

[Unreleased]: https://github.com/stephane-voltz/esp32-4in2/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/stephane-voltz/esp32-4in2/releases/tag/v1.0.0
