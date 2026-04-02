"""
Local component database — fast lookup for common electronics parts.
Returns structured data without any AI call.
India-focused availability (Robu, Evelta, Amazon India, local markets).
"""

COMPONENTS_DB: dict[str, dict] = {

    "LM7805": {
        "type": "Linear Voltage Regulator",
        "description": (
            "Fixed +5V positive linear voltage regulator. Industry-standard IC used to "
            "regulate unregulated DC input down to a stable 5V output. Available in TO-220, "
            "TO-92, and D2PAK packages."
        ),
        "specs": [
            "Output voltage: 5V (fixed)",
            "Input voltage: 7V – 35V",
            "Output current: 1.5A maximum",
            "Dropout voltage: ~2V (input must be ≥7V for 5V out)",
            "Quiescent current: 8mA typical",
            "Operating temperature: 0°C – 125°C",
            "Packages: TO-220, TO-92, D2PAK",
        ],
        "alternatives": [
            "L7805CV (ST Micro, pin-compatible)",
            "NCP7805 (ON Semi, lower quiescent current)",
            "LD1117-5.0 (LDO, lower dropout ~1.2V)",
            "LM2940-5 (LDO alternative, better efficiency)",
            "AMS1117-5.0 (SOT-223, SMD-friendly)",
        ],
        "availability": {
            "robu": "Robu.in — search 'LM7805', ₹15–25 each",
            "evelta": "Evelta.com — available in packs",
            "probots": "Probots.co.in — stocked individually",
            "amazon": "Amazon India — packs of 5 or 10, ₹60–120",
            "local": "Widely available at Lamington Road (Mumbai), SP Road (Bengaluru), Palika Bazaar (Delhi) — ₹10–20 each",
        },
        "common_issues": [
            "Overheats without a heatsink when current exceeds ~500mA — always add heatsink for >300mA loads",
            "Input must be at least 7V for stable 5V output (2V dropout minimum)",
            "Add 0.33µF on input and 0.1µF on output for stability (per datasheet)",
            "Very inefficient: power dissipated = (Vin − 5V) × Iout; use a buck converter for battery projects",
            "Reverse polarity will permanently damage the IC — add a diode or MOSFET protection",
        ],
    },

    "LED": {
        "type": "Light Emitting Diode",
        "description": (
            "Semiconductor p-n junction device that emits light when forward-biased. "
            "Available in 3mm, 5mm through-hole and various SMD sizes. "
            "Colour determines forward voltage (Vf)."
        ),
        "specs": [
            "Forward voltage (Vf): 1.8–2.2V (red/yellow/orange), 3.0–3.4V (blue/white/green)",
            "Forward current (If): 20mA typical (through-hole standard)",
            "Peak reverse voltage: 5V maximum",
            "Luminous intensity: 150–2000 mcd (general purpose)",
            "Half-angle: ±15° – ±60° depending on lens",
            "Packages: 3mm, 5mm through-hole; 0402, 0603, 0805, 1206 SMD",
        ],
        "alternatives": [
            "RGB LED (WS2812B / NeoPixel, individually addressable)",
            "High-brightness LED (1W, 3W power LEDs)",
            "SMD LED 0805 (space-saving, PCB-mount)",
            "Infrared LED TSAL6400 (for IR communication/remote)",
            "UV LED 5mm (for fluorescence/curing)",
        ],
        "availability": {
            "robu": "Robu.in — packs of 100, ₹50–80",
            "evelta": "Evelta.com — individual colours in bags",
            "amazon": "Amazon India — 100-piece mixed packs, ₹80–150",
            "local": "Any electronics market — ₹2–5 each; grab mixed colour bags for ₹50",
        },
        "common_issues": [
            "Always use a current-limiting resistor: R = (Vcc − Vf) / If  (e.g. 5V, red LED: R = (5−2) / 0.02 = 150Ω)",
            "Polarity is critical: anode (long leg / flat side marked +) to the positive rail",
            "Blue and white LEDs have Vf ≈ 3.3V — a 3.3V circuit leaves almost no headroom, use PWM dimming",
            "Directly connecting to 5V without a resistor will instantly blow the LED",
            "SMD LEDs need a reflow oven or hot-air station; avoid prolonged hand-soldering heat",
        ],
    },

    "NE555": {
        "type": "Timer IC",
        "description": (
            "Highly versatile 8-pin timer IC used for generating precise timing pulses, "
            "oscillations (astable mode), and single-shot delays (monostable mode). "
            "One of the most popular ICs ever made."
        ),
        "specs": [
            "Supply voltage: 4.5V – 15V (CMOS variant: 2V – 15V)",
            "Output current: 200mA source/sink",
            "Timing range: microseconds to hours",
            "Operating temperature: 0°C – 70°C (commercial), −55°C – 125°C (military)",
            "Package: DIP-8, SOP-8",
            "Oscillation frequency: DC – ~500kHz",
        ],
        "alternatives": [
            "LMC555 (CMOS, lower power, 2V–15V)",
            "ICM7555 (ultra-low power CMOS)",
            "NE556 (dual 555 in one package)",
            "Attiny85 (microcontroller for complex timing logic)",
        ],
        "availability": {
            "robu": "Robu.in — ₹8–15 each",
            "evelta": "Evelta.com — individually stocked",
            "amazon": "Amazon India — packs of 10, ₹60–100",
            "local": "Available everywhere — ₹5–10 each at local shops",
        },
        "common_issues": [
            "In astable mode, duty cycle cannot be below 50% with standard RC network — use a diode bypass trick",
            "Power supply noise can cause false triggering — add 0.01µF decoupling cap on pin 5 (control voltage)",
            "Output can only source/sink 200mA — buffer with a transistor or MOSFET for heavier loads",
            "CMOS LMC555 required for 3.3V systems; NE555 needs minimum 4.5V",
        ],
    },

    "L298N": {
        "type": "H-Bridge Motor Driver",
        "description": (
            "Dual full H-bridge motor driver IC capable of driving two DC motors or one stepper motor. "
            "Commonly used with Arduino and Raspberry Pi for robotics projects. "
            "Available as a ready-to-use module with onboard 5V regulator."
        ),
        "specs": [
            "Logic supply voltage: 5V",
            "Motor supply voltage: 6V – 46V",
            "Output current: 2A per channel (4A peak per channel)",
            "Total continuous current: 4A",
            "Channels: 2 independent H-bridges",
            "Package: Multiwatt-15",
        ],
        "alternatives": [
            "TB6612FNG (more efficient, lower dropout, 1.2A continuous)",
            "DRV8833 (lower voltage, 1.5A, less heat)",
            "MX1508 (cheap module for small motors)",
            "L293D (lower current, DIP-16 package)",
        ],
        "availability": {
            "robu": "Robu.in — module with heatsink, ₹120–180",
            "evelta": "Evelta.com — available as module",
            "amazon": "Amazon India — ₹100–200 for module",
            "local": "SP Road, Lamington Road — ₹80–150",
        },
        "common_issues": [
            "L298N drops ~2V per H-bridge, so motors see Vmot − 2V — use 7.4V for a 6V motor",
            "Generates significant heat at full load — always mount the heatsink included with the module",
            "Add flyback diodes if using the bare IC (modules usually include them)",
            "Enable pins must be HIGH for motor to run — easy to forget",
            "Not recommended for motors above 2A continuous — use TB6612 or IFX9201 instead",
        ],
    },

    "BC547": {
        "type": "NPN Bipolar Junction Transistor (BJT)",
        "description": (
            "General-purpose small-signal NPN BJT transistor. Used for amplification "
            "and switching applications. TO-92 package. "
            "One of the most common transistors in hobbyist electronics."
        ),
        "specs": [
            "Collector-base voltage (Vcbo): 50V",
            "Collector-emitter voltage (Vceo): 45V",
            "Emitter-base voltage (Vebo): 6V",
            "Continuous collector current (Ic): 100mA",
            "DC current gain (hFE): 110 – 800",
            "Package: TO-92",
        ],
        "alternatives": [
            "2N2222 (higher current, 600mA, TO-18 or TO-92)",
            "BC548 (lower Vceo 30V, lower noise)",
            "S8050 (Chinese equivalent, higher current)",
            "2N3904 (US equivalent, widely used)",
            "MMBT547 (SMD SOT-23 equivalent)",
        ],
        "availability": {
            "robu": "Robu.in — packs of 10, ₹25–40",
            "evelta": "Evelta.com — individually stocked",
            "amazon": "Amazon India — 50-piece packs, ₹80–120",
            "local": "Any electronics shop — ₹2–5 each",
        },
        "common_issues": [
            "BC547 can only handle 100mA collector current — use 2N2222 or TIP31 for heavier loads",
            "Always calculate base resistor: Rb = (Vcc − 0.7) / (Ic / hFE × 10) for saturation",
            "Pinout is EBC (Emitter-Base-Collector) in TO-92 — verify before soldering",
            "High hFE variance (110–800) between units — design for worst case (hFE = 110)",
        ],
    },

    "ESP32": {
        "type": "WiFi + Bluetooth Microcontroller Module",
        "description": (
            "Dual-core 240MHz Xtensa LX6 microcontroller with integrated 2.4GHz WiFi and Bluetooth 4.2/BLE. "
            "Supports Arduino, MicroPython, and ESP-IDF. "
            "Popular for IoT projects, web servers, and wireless sensor nodes."
        ),
        "specs": [
            "CPU: Dual-core Xtensa LX6 @ up to 240MHz",
            "Flash: 4MB (typical module)",
            "RAM: 520KB SRAM",
            "WiFi: 802.11 b/g/n 2.4GHz",
            "Bluetooth: v4.2 BR/EDR + BLE",
            "GPIO: 34 programmable pins",
            "ADC: 12-bit, up to 18 channels",
            "Supply voltage: 3.3V (module), 5V via USB",
        ],
        "alternatives": [
            "ESP8266 (WiFi only, cheaper, less powerful)",
            "ESP32-S3 (USB-OTG, AI acceleration, newer)",
            "ESP32-C3 (RISC-V, BLE only, lower cost)",
            "Raspberry Pi Pico W (ARM Cortex M0+, WiFi via CYW43439)",
            "Arduino Nano 33 IoT (more expensive, Arduino ecosystem)",
        ],
        "availability": {
            "robu": "Robu.in — ESP32 DevKit, ₹350–500",
            "evelta": "Evelta.com — ESP32 30-pin/38-pin variants",
            "amazon": "Amazon India — ₹300–600, various form factors",
            "local": "SP Road, Lamington Road — ₹250–400",
        },
        "common_issues": [
            "GPIO34–39 are input-only — do not use for output",
            "ADC2 pins are unusable when WiFi is active — use ADC1 for analog readings",
            "Draws 240mA during WiFi TX — power with adequate supply, not USB-limited sources",
            "3.3V logic only — 5V signals will damage GPIO; use level shifters with 5V devices",
            "Flash mode strapping pins (GPIO0, GPIO2, GPIO15) must be correct at boot",
        ],
    },

    "ARDUINO UNO": {
        "type": "Microcontroller Development Board",
        "description": (
            "Open-source AVR ATmega328P microcontroller development board. "
            "The most popular beginner platform for learning electronics and embedded programming. "
            "5V logic, USB programming via ATmega16U2."
        ),
        "specs": [
            "MCU: ATmega328P @ 16MHz",
            "Flash: 32KB (0.5KB used by bootloader)",
            "SRAM: 2KB",
            "EEPROM: 1KB",
            "Digital I/O: 14 pins (6 PWM)",
            "Analog input: 6 pins (10-bit ADC)",
            "Operating voltage: 5V",
            "Input voltage: 7–12V (barrel jack)",
        ],
        "alternatives": [
            "Arduino Nano (smaller form factor, same MCU)",
            "Arduino Mega 2560 (more pins, larger flash)",
            "ESP32 (WiFi/BT, more powerful, 3.3V)",
            "STM32 Blue Pill (faster, more peripherals, cheaper)",
            "Raspberry Pi Pico (RP2040, dual-core, affordable)",
        ],
        "availability": {
            "robu": "Robu.in — original Arduino, ₹2000–2500; compatible clone ₹350–500",
            "evelta": "Evelta.com — Uno R3 compatible, ₹350–450",
            "amazon": "Amazon India — clone boards ₹300–600",
            "local": "Widely available — clones for ₹250–400 at electronics markets",
        },
        "common_issues": [
            "Only 2KB SRAM — String class and Serial.print usage can cause memory fragmentation and crashes",
            "No native floating-point hardware — float operations are slow (uses software emulation)",
            "5V logic — connecting to 3.3V devices (ESP32, sensors) requires level shifting",
            "328P has only one UART — SoftwareSerial needed for additional serial ports (slow and interrupt-heavy)",
            "CH340 clones need separate USB driver on Windows — use Zadig tool",
        ],
    },

    "LM358": {
        "type": "Dual Operational Amplifier (Op-Amp)",
        "description": (
            "Dual internally-compensated op-amp designed for single-supply operation. "
            "Common in signal conditioning, comparators, active filters, and instrumentation circuits. "
            "Can operate from a single 3V–32V supply."
        ),
        "specs": [
            "Supply voltage: 3V – 32V (single) or ±1.5V – ±16V (dual)",
            "Input offset voltage: 2mV typical",
            "Input bias current: 45nA typical",
            "Gain-bandwidth product: 1MHz",
            "Slew rate: 0.6V/µs",
            "Input common-mode voltage range: 0V – Vcc−1.5V",
            "Package: DIP-8, SOP-8",
        ],
        "alternatives": [
            "LM393 (comparator, faster, open-collector output)",
            "LM741 (single op-amp, requires dual supply)",
            "TL072 (JFET input, low noise, better for audio)",
            "MCP6002 (rail-to-rail, 1.8V operation, modern)",
            "LM324 (quad op-amp, same family)",
        ],
        "availability": {
            "robu": "Robu.in — ₹10–20 each",
            "evelta": "Evelta.com — individually stocked",
            "amazon": "Amazon India — packs of 10, ₹70–120",
            "local": "Available at any electronics shop — ₹8–15 each",
        },
        "common_issues": [
            "Output cannot swing to Vcc — limited to Vcc−1.5V; use rail-to-rail op-amp if needed",
            "Slew rate 0.6V/µs is slow — not suitable for audio above 10kHz or high-frequency signals",
            "Input must not exceed Vcc or go below GND — violating this causes phase reversal (output inverts)",
            "1MHz GBW means gain of 100 only works reliably below 10kHz",
        ],
    },
}
