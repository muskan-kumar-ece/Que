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

    # ═══════════════════════════════════════════════════════════════════════════
    # POWER — Regulators, Buck/Boost converters
    # ═══════════════════════════════════════════════════════════════════════════

    "LM1117": {
        "type": "Low-Dropout (LDO) Voltage Regulator",
        "description": (
            "800mA fixed or adjustable low-dropout linear regulator. Available in 1.8V, 2.5V, "
            "3.3V, and 5V variants. Drop voltage ~1.2V. SOT-223 or TO-252 package."
        ),
        "specs": [
            "Output voltage: 1.8V / 2.5V / 3.3V / 5V (fixed) or 1.25–13.8V (adjustable)",
            "Output current: 800mA maximum",
            "Dropout voltage: 1.2V at 800mA",
            "Line regulation: 0.2% typical",
            "Load regulation: 0.4% typical",
            "Package: SOT-223, TO-252 (DPAK)",
        ],
        "alternatives": [
            "AMS1117 (pin-compatible, more common in China-sourced modules)",
            "AP2112 (lower dropout 250mV, 600mA)",
            "MCP1700 (250mA, ultra-low quiescent 1.6µA)",
            "LM7805 (higher current 1.5A, higher dropout ~2V)",
        ],
        "availability": {
            "robu": "Robu.in — ₹12–20 each",
            "evelta": "Evelta.com — individually stocked",
            "amazon": "Amazon India — packs of 10, ₹80–120",
            "local": "Lamington Road, SP Road — ₹8–15 each",
        },
        "common_issues": [
            "Dropout is 1.2V — input must be at least Vout + 1.2V for regulation",
            "Requires 10µF tantalum or 22µF ceramic on output for stability (ESR-sensitive)",
            "Heat dissipation limited in SOT-223 — derate above 500mA without copper pour",
            "Easily confused with AMS1117 which has slightly different thermal characteristics",
        ],
    },

    "AMS1117": {
        "type": "Low-Dropout (LDO) Voltage Regulator",
        "description": (
            "1A fixed-output LDO voltage regulator. The most common 3.3V regulator on Chinese "
            "development boards and ESP modules. SOT-223 package."
        ),
        "specs": [
            "Output voltage: 1.2V / 1.5V / 1.8V / 2.5V / 3.3V / 5.0V (fixed)",
            "Output current: 1A maximum",
            "Dropout voltage: 1.3V at 1A",
            "Line regulation: 0.2% typical",
            "Operating temperature: −40°C to +125°C",
            "Package: SOT-223",
        ],
        "alternatives": [
            "LM1117 (original TI design, pin-compatible)",
            "AP2112-3.3 (lower dropout 250mV, 600mA)",
            "XC6206 (SOT-23, 200mA, very low quiescent)",
            "RT9013 (500mA, low noise, very low dropout)",
        ],
        "availability": {
            "robu": "Robu.in — ₹8–15 each (3.3V most common)",
            "evelta": "Evelta.com — stocked individually",
            "amazon": "Amazon India — packs of 10, ₹50–90",
            "local": "Available at most component shops — ₹5–12 each",
        },
        "common_issues": [
            "Needs 22µF capacitor on output for stability — ceramic ok but ESR must be >0.1Ω",
            "Gets very hot at high current — max continuous 800mA without heatsink copper pour",
            "Many counterfeit AMS1117s on the market — verify output with multimeter",
            "1.3V dropout means 3.3V output needs at least 4.6V input",
        ],
    },

    "XL4015": {
        "type": "Buck (Step-Down) DC-DC Converter",
        "description": (
            "5A adjustable step-down switching regulator IC. Used in high-current "
            "buck converter modules with 96% efficiency. Commonly found on red pre-built modules."
        ),
        "specs": [
            "Input voltage: 8V – 36V",
            "Output voltage: 1.25V – 32V (adjustable via potentiometer on module)",
            "Output current: 5A maximum (with heatsink)",
            "Switching frequency: 180kHz",
            "Efficiency: up to 96%",
            "Package: TO-263-5 (module form factor common)",
        ],
        "alternatives": [
            "LM2596 (3A, lower current, very common module)",
            "MP1584 (3A, smaller, higher switching frequency)",
            "XL4016 (8A, higher current version)",
            "LM2576 (3A, simpler design, 52kHz)",
        ],
        "availability": {
            "robu": "Robu.in — module ₹80–150",
            "evelta": "Evelta.com — module available",
            "amazon": "Amazon India — module ₹60–120",
            "local": "SP Road, Lamington Road — ₹50–100 as module",
        },
        "common_issues": [
            "Module potentiometer is fragile — set voltage BEFORE connecting load",
            "Needs adequate input capacitors — add 100µF electrolytic if module lacks one",
            "Inductor must handle peak current — undersized inductors cause saturation and overheating",
            "Not suitable for noise-sensitive analog circuits — switching noise on output",
        ],
    },

    "MP1584": {
        "type": "Buck (Step-Down) DC-DC Converter Module",
        "description": (
            "Ultra-small 3A step-down converter module. High switching frequency (1.5MHz) "
            "allows tiny inductor and capacitors. Popular for compact projects."
        ),
        "specs": [
            "Input voltage: 4.5V – 28V",
            "Output voltage: 0.8V – 20V (adjustable)",
            "Output current: 3A maximum",
            "Switching frequency: 1.5MHz",
            "Efficiency: up to 92%",
            "Module size: ~22mm × 17mm",
        ],
        "alternatives": [
            "LM2596 (3A, larger module, 150kHz)",
            "XL4015 (5A, larger, 180kHz)",
            "TPS5430 (3A, TI, industrial grade)",
            "AP3216 (ultra-small, 1.5A)",
        ],
        "availability": {
            "robu": "Robu.in — module ₹40–70",
            "evelta": "Evelta.com — stocked",
            "amazon": "Amazon India — packs of 5, ₹150–250",
            "local": "Component shops — ₹30–60 per module",
        },
        "common_issues": [
            "Tiny potentiometer is very sensitive — turn slowly to set voltage",
            "3A rating assumes good thermal dissipation — derate to 2A for continuous without airflow",
            "Not recommended for battery charging — no current limiting built in",
            "High switching frequency can interfere with AM radio and some sensors",
        ],
    },

    "LM2596": {
        "type": "Buck (Step-Down) DC-DC Converter",
        "description": (
            "3A adjustable step-down switching regulator. One of the most common buck modules "
            "in hobby electronics. Available as pre-built adjustable modules with potentiometer."
        ),
        "specs": [
            "Input voltage: 4.5V – 40V",
            "Output voltage: 1.23V – 37V (adjustable)",
            "Output current: 3A maximum",
            "Switching frequency: 150kHz",
            "Efficiency: up to 92%",
            "Package: TO-263-5 / D2PAK (module common)",
        ],
        "alternatives": [
            "MP1584 (3A, smaller module, 1.5MHz)",
            "XL4015 (5A, higher current)",
            "LM2576 (3A, simpler, 52kHz switching)",
            "TPS54331 (3A, TI, better line regulation)",
        ],
        "availability": {
            "robu": "Robu.in — module ₹50–100",
            "evelta": "Evelta.com — stocked as module",
            "amazon": "Amazon India — module ₹40–80, packs of 5 ₹180–300",
            "local": "Very common — ₹30–70 per module at electronics bazaars",
        },
        "common_issues": [
            "Many counterfeit LM2596 ICs — verify switching waveform with oscilloscope",
            "Module potentiometer can drift — check output voltage periodically",
            "150kHz switching causes noise — add LC filter for sensitive loads",
            "3A is theoretical max — practical limit is ~2.5A continuous without heatsink",
        ],
    },

    "LM7812": {
        "type": "Linear Voltage Regulator (12V)",
        "description": (
            "Fixed +12V positive linear voltage regulator. TO-220 package. "
            "Used where stable 12V is needed from an unregulated supply (>14V)."
        ),
        "specs": [
            "Output voltage: 12V (fixed)",
            "Input voltage: 14.5V – 35V",
            "Output current: 1.5A maximum",
            "Dropout voltage: ~2.5V",
            "Quiescent current: 8mA typical",
            "Package: TO-220",
        ],
        "alternatives": [
            "L7812CV (ST Micro, pin-compatible)",
            "LM317 (adjustable, set to 12V with resistors)",
            "LM2596 module set to 12V (switching, efficient)",
            "78M12 (500mA, smaller TO-252)",
        ],
        "availability": {
            "robu": "Robu.in — ₹15–25 each",
            "evelta": "Evelta.com — individually stocked",
            "amazon": "Amazon India — packs of 5, ₹50–90",
            "local": "Widely available — ₹10–20 each",
        },
        "common_issues": [
            "2.5V dropout — needs at least 14.5V input for clean 12V output",
            "Very inefficient at high (Vin−12V)×Iout dissipation — heatsink mandatory above 300mA",
            "Add 0.33µF on input and 0.1µF on output per datasheet",
            "Not suitable for battery-powered projects — use a buck converter instead",
        ],
    },

    "LM317": {
        "type": "Adjustable Linear Voltage Regulator",
        "description": (
            "3-terminal adjustable positive voltage regulator. Output from 1.25V to 37V "
            "set by two external resistors. TO-220 package. Industry standard since 1970s."
        ),
        "specs": [
            "Output voltage: 1.25V – 37V (adjustable)",
            "Output current: 1.5A maximum",
            "Dropout voltage: ~2V minimum",
            "Line regulation: 0.01% / V",
            "Load regulation: 0.1%",
            "Package: TO-220, TO-92 (LM317L, 100mA)",
        ],
        "alternatives": [
            "LM338 (5A, same pinout, higher current)",
            "LM350 (3A, same pinout)",
            "LM1117 (fixed voltages, LDO, lower dropout)",
            "LM2596 module (switching, adjustable, efficient)",
        ],
        "availability": {
            "robu": "Robu.in — ₹15–30 each",
            "evelta": "Evelta.com — individually stocked",
            "amazon": "Amazon India — packs of 5, ₹60–100",
            "local": "Available everywhere — ₹10–25 each",
        },
        "common_issues": [
            "Vout = 1.25V × (1 + R2/R1) — always add 240Ω for R1 (standard design)",
            "Needs minimum 5mA load for regulation — add a bleed resistor if load can go to zero",
            "2V dropout — Vin must be at least Vout + 2V",
            "Output capacitor (1µF minimum) required for stability",
        ],
    },

    # ═══════════════════════════════════════════════════════════════════════════
    # MICROCONTROLLERS
    # ═══════════════════════════════════════════════════════════════════════════

    "ATMEGA328P": {
        "type": "8-bit AVR Microcontroller",
        "description": (
            "The MCU at the heart of the Arduino Uno. 8-bit AVR RISC architecture, "
            "32KB flash, 2KB SRAM, 1KB EEPROM. DIP-28 package available for breadboarding."
        ),
        "specs": [
            "Architecture: 8-bit AVR RISC",
            "Clock speed: up to 20MHz (16MHz on Arduino Uno)",
            "Flash: 32KB (0.5KB bootloader)",
            "SRAM: 2KB",
            "EEPROM: 1KB",
            "I/O pins: 23 (in DIP-28)",
            "ADC: 6 channels, 10-bit",
            "Supply voltage: 1.8V – 5.5V",
        ],
        "alternatives": [
            "ATmega168 (16KB flash, lower cost, pin-compatible)",
            "ATmega2560 (256KB flash, 86 I/O, Arduino Mega MCU)",
            "ATtiny85 (8-pin, 8KB flash, tiny projects)",
            "STM32F103C8T6 (32-bit ARM, much faster, similar price)",
        ],
        "availability": {
            "robu": "Robu.in — DIP-28 with bootloader, ₹150–250",
            "evelta": "Evelta.com — with or without bootloader",
            "amazon": "Amazon India — ₹130–280 (DIP-28 or SMD)",
            "local": "Electronics bazaars — ₹120–200 (ensure bootloader is pre-loaded)",
        },
        "common_issues": [
            "Only 2KB SRAM — large arrays and String class cause heap fragmentation and crashes",
            "Needs 16MHz crystal + 22pF caps for Arduino-compatible clock — don't forget them on bare chips",
            "Program with ICSP (MISO, MOSI, SCK, RESET) if bootloader is missing",
            "RESET pin must have 10kΩ pull-up to VCC — floating RESET causes random resets",
            "ADC reference defaults to VCC — use analogReference(INTERNAL) for 1.1V precision measurements",
        ],
    },

    "STM32F103": {
        "type": "32-bit ARM Cortex-M3 Microcontroller",
        "description": (
            "ARM Cortex-M3 based microcontroller running at 72MHz. The 'Blue Pill' board uses this IC. "
            "Much more powerful than AVR at similar price. Popular for intermediate projects."
        ),
        "specs": [
            "Core: ARM Cortex-M3 @ 72MHz",
            "Flash: 64KB (C8 variant) or 128KB (CB variant)",
            "SRAM: 20KB",
            "GPIO: 37 pins (LQFP-48)",
            "ADC: 2× 12-bit, up to 1Msps",
            "UART: 3, SPI: 2, I2C: 2",
            "USB: Full-speed device",
            "Supply voltage: 2.0V – 3.6V (3.3V logic)",
        ],
        "alternatives": [
            "STM32F401 (Cortex-M4, FPU, higher performance)",
            "ESP32 (WiFi+BT, dual-core, but more power)",
            "RP2040 (dual-core Cortex-M0+, Raspberry Pi Pico)",
            "ATmega328P (simpler, 5V tolerant, Arduino ecosystem)",
        ],
        "availability": {
            "robu": "Robu.in — Blue Pill board, ₹150–250",
            "evelta": "Evelta.com — Blue Pill stocked",
            "amazon": "Amazon India — Blue Pill ₹120–300",
            "local": "Electronics markets — ₹100–200 (beware clones with wrong USB resistor)",
        },
        "common_issues": [
            "Blue Pill boards ship with wrong USB pull-up resistor (10kΩ instead of 1.5kΩ on PA12) — replace for USB to work",
            "3.3V logic only — 5V on GPIO will damage the chip (some pins are 5V-tolerant, check datasheet)",
            "Programming requires ST-Link or USB DFU bootloader — not plug-and-play like Arduino",
            "STM32duino core available but not all Arduino libraries are compatible",
        ],
    },

    "ESP8266": {
        "type": "WiFi Microcontroller Module",
        "description": (
            "Low-cost WiFi-enabled microcontroller. The ESP-01 and NodeMCU (ESP-12E) modules "
            "brought IoT to hobby electronics. 80MHz Tensilica core, 802.11 b/g/n."
        ),
        "specs": [
            "CPU: Tensilica L106 @ 80MHz (overclockable to 160MHz)",
            "Flash: 1MB (ESP-01) to 4MB (ESP-12E/NodeMCU)",
            "RAM: 80KB user SRAM",
            "WiFi: 802.11 b/g/n 2.4GHz",
            "GPIO: 4 (ESP-01) to 11 (ESP-12E)",
            "ADC: 1 channel, 10-bit (0–1V range)",
            "Supply voltage: 3.3V",
        ],
        "alternatives": [
            "ESP32 (faster, dual-core, BT + WiFi, more GPIO)",
            "ESP32-C3 (RISC-V, BLE, similar price)",
            "Arduino Nano 33 IoT (SAMD21 + WiFi, Arduino ecosystem)",
            "Raspberry Pi Pico W (RP2040 + WiFi)",
        ],
        "availability": {
            "robu": "Robu.in — ESP-01 ₹80–120, NodeMCU ₹200–350",
            "evelta": "Evelta.com — ESP-01, ESP-12E, NodeMCU all stocked",
            "amazon": "Amazon India — NodeMCU ₹180–350",
            "local": "Very common — ESP-01 ₹60–100, NodeMCU ₹150–250",
        },
        "common_issues": [
            "ESP-01 has only 2 usable GPIO pins (GPIO0, GPIO2) — very limiting for complex projects",
            "3.3V only — 5V on any pin will kill it instantly",
            "Peak WiFi TX current is ~300mA — do NOT power from Arduino 3.3V pin (max 50mA)",
            "GPIO0 must be HIGH at boot for normal mode, LOW for flash mode — watch your wiring",
            "Only 1 ADC (10-bit, 0–1V) — use external ADC for multiple analog reads",
        ],
    },

    "RASPBERRY PI PICO": {
        "type": "Microcontroller Development Board",
        "description": (
            "RP2040-based microcontroller board from Raspberry Pi Foundation. Dual-core "
            "ARM Cortex-M0+ at 133MHz. Very affordable, supports MicroPython and C/C++."
        ),
        "specs": [
            "CPU: Dual-core ARM Cortex-M0+ @ 133MHz",
            "Flash: 2MB (external QSPI flash)",
            "SRAM: 264KB",
            "GPIO: 26 multi-function pins",
            "ADC: 3 channels, 12-bit",
            "PIO: 2× programmable I/O state machines (8 total)",
            "USB: 1.1 host/device",
            "Supply voltage: 1.8V – 5.5V (via VSYS)",
        ],
        "alternatives": [
            "Raspberry Pi Pico W (adds WiFi + BT via CYW43439)",
            "ESP32 (WiFi+BT built-in, more memory)",
            "Arduino Nano Every (ATmega4809, Arduino ecosystem)",
            "STM32F103 Blue Pill (72MHz ARM, more peripherals)",
        ],
        "availability": {
            "robu": "Robu.in — ₹350–500",
            "evelta": "Evelta.com — stocked",
            "amazon": "Amazon India — ₹300–550",
            "local": "Electronics markets — ₹250–400",
        },
        "common_issues": [
            "No WiFi on base Pico — use Pico W if networking is needed",
            "3.3V GPIO — use level shifters for 5V peripherals",
            "No EEPROM — use flash storage or external I2C EEPROM",
            "ADC reference is 3.3V — cannot read voltages above 3.3V without divider",
            "PIO state machines are powerful but have a steep learning curve",
        ],
    },

    "ATTINY85": {
        "type": "8-bit AVR Microcontroller (Tiny)",
        "description": (
            "Ultra-small 8-pin AVR microcontroller. 8KB flash, 512B SRAM. Perfect for "
            "tiny standalone projects like LED controllers, timers, and sensors."
        ),
        "specs": [
            "Architecture: 8-bit AVR RISC",
            "Clock: up to 20MHz (8MHz internal oscillator)",
            "Flash: 8KB",
            "SRAM: 512 bytes",
            "EEPROM: 512 bytes",
            "I/O pins: 6 (in 8-pin DIP/SOIC)",
            "ADC: 4 channels, 10-bit",
            "Supply voltage: 2.7V – 5.5V",
        ],
        "alternatives": [
            "ATtiny84 (14-pin, 12 I/O, 8KB flash)",
            "ATtiny13A (1KB flash, even smaller/cheaper)",
            "PIC12F675 (Microchip, 8-pin, similar capability)",
            "ESP32-C3 (overkill but adds WiFi, similar price)",
        ],
        "availability": {
            "robu": "Robu.in — ₹80–130 each",
            "evelta": "Evelta.com — DIP-8 and SOIC-8",
            "amazon": "Amazon India — ₹80–150, packs of 5 ₹300–400",
            "local": "Electronics markets — ₹60–100 each",
        },
        "common_issues": [
            "Only 512 bytes SRAM — no room for Serial or large buffers",
            "Program via ISP (Arduino as ISP) — no USB bootloader by default",
            "Digispark boards (USB-enabled ATtiny85) have flaky USB detection on some PCs",
            "Internal 8MHz oscillator has ±10% accuracy — not suitable for precise timing",
        ],
    },

    # ═══════════════════════════════════════════════════════════════════════════
    # SENSORS
    # ═══════════════════════════════════════════════════════════════════════════

    "DHT11": {
        "type": "Temperature & Humidity Sensor",
        "description": (
            "Basic digital temperature and humidity sensor. Single-wire serial interface. "
            "Very popular for weather stations and environment monitoring projects."
        ),
        "specs": [
            "Humidity range: 20–80% RH (±5% accuracy)",
            "Temperature range: 0–50°C (±2°C accuracy)",
            "Sampling rate: 1 reading per second maximum",
            "Supply voltage: 3.3V – 5.5V",
            "Output: single-wire digital signal (proprietary protocol)",
            "Package: 4-pin (pin 3 is NC)",
        ],
        "alternatives": [
            "DHT22 / AM2302 (wider range, better accuracy, same pinout)",
            "BME280 (I2C, temperature + humidity + pressure, much more accurate)",
            "SHT31 (I2C, ±2% RH, ±0.3°C, professional grade)",
            "DS18B20 (temperature only, 1-Wire, ±0.5°C, waterproof versions available)",
        ],
        "availability": {
            "robu": "Robu.in — ₹80–120",
            "evelta": "Evelta.com — stocked",
            "amazon": "Amazon India — ₹60–130 (module with pull-up)",
            "local": "Very common — ₹50–100 at electronics shops",
        },
        "common_issues": [
            "Needs 4.7kΩ–10kΩ pull-up resistor on data line — modules usually include it",
            "Maximum 1 reading per second — faster polling returns stale data or errors",
            "±5% humidity accuracy is poor — use DHT22 or BME280 for serious applications",
            "Long wires (>5m) cause read failures — keep wires short or add stronger pull-up",
            "Library timing is critical — disable interrupts during read on AVR",
        ],
    },

    "DHT22": {
        "type": "Temperature & Humidity Sensor (Precision)",
        "description": (
            "Improved version of DHT11 with wider range and better accuracy. "
            "Same single-wire protocol. Also known as AM2302."
        ),
        "specs": [
            "Humidity range: 0–100% RH (±2% accuracy)",
            "Temperature range: −40°C to 80°C (±0.5°C accuracy)",
            "Sampling rate: 1 reading per 2 seconds",
            "Supply voltage: 3.3V – 5.5V",
            "Output: single-wire digital signal",
            "Package: 4-pin (same as DHT11 pinout)",
        ],
        "alternatives": [
            "BME280 (I2C, adds pressure, faster, more accurate)",
            "SHT31 (I2C, ±2% RH, ±0.3°C, industrial grade)",
            "Si7021 (I2C, ±3% RH, ±0.4°C, Adafruit breakout available)",
            "DHT11 (cheaper but less accurate)",
        ],
        "availability": {
            "robu": "Robu.in — ₹150–250",
            "evelta": "Evelta.com — stocked",
            "amazon": "Amazon India — ₹130–280 (module with breakout)",
            "local": "Electronics markets — ₹120–200",
        },
        "common_issues": [
            "Only 1 reading per 2 seconds — slower than DHT11",
            "Still uses proprietary single-wire protocol — not as robust as I2C sensors",
            "Moisture condensation on sensor can give 100% RH falsely — use conformal coating for outdoor use",
            "Same pull-up resistor requirement as DHT11 (4.7kΩ–10kΩ on data)",
        ],
    },

    "MPU6050": {
        "type": "6-Axis IMU (Accelerometer + Gyroscope)",
        "description": (
            "MEMS 3-axis accelerometer and 3-axis gyroscope combined in one IC. I2C interface. "
            "Widely used for drones, balancing robots, motion tracking, and gesture detection."
        ),
        "specs": [
            "Accelerometer range: ±2g / ±4g / ±8g / ±16g (selectable)",
            "Gyroscope range: ±250 / ±500 / ±1000 / ±2000 °/s (selectable)",
            "ADC resolution: 16-bit",
            "Interface: I2C (up to 400kHz)",
            "I2C address: 0x68 (AD0=LOW) or 0x69 (AD0=HIGH)",
            "Supply voltage: 3.3V (module includes regulator for 5V)",
            "DMP (Digital Motion Processor): built-in sensor fusion",
        ],
        "alternatives": [
            "MPU9250 (adds 3-axis magnetometer, 9-DOF)",
            "BMI160 (newer Bosch IMU, lower power)",
            "LSM6DS3 (ST, 6-axis, lower noise)",
            "ICM-20948 (TDK, 9-axis, successor to MPU9250)",
        ],
        "availability": {
            "robu": "Robu.in — GY-521 module, ₹80–150",
            "evelta": "Evelta.com — GY-521 breakout",
            "amazon": "Amazon India — GY-521 ₹60–150",
            "local": "Electronics markets — ₹50–120",
        },
        "common_issues": [
            "Gyroscope drifts over time — use DMP or complementary filter for stable angles",
            "I2C pull-ups required if not on module — 4.7kΩ to VCC on SDA and SCL",
            "Module GND and VCC must be connected before I2C lines — hot-plugging can latch up IC",
            "AD0 pin sets I2C address — only two MPU6050s on one bus (0x68 and 0x69)",
            "Interrupt pin (INT) needed for DMP — connect to a GPIO with interrupt capability",
        ],
    },

    "HC-SR04": {
        "type": "Ultrasonic Distance Sensor",
        "description": (
            "4-pin ultrasonic ranging module. Measures distance by timing echo of 40kHz pulse. "
            "Range: 2cm – 400cm. The most common distance sensor in robotics projects."
        ),
        "specs": [
            "Measuring range: 2cm – 400cm",
            "Accuracy: ±3mm",
            "Measuring angle: ~15° cone",
            "Trigger: 10µs HIGH pulse on TRIG pin",
            "Echo: pulse width proportional to distance (time × 0.034 / 2 = cm)",
            "Supply voltage: 5V (some modules accept 3.3V)",
        ],
        "alternatives": [
            "VL53L0X (laser time-of-flight, I2C, more accurate, shorter range)",
            "US-015 (narrower beam, similar range)",
            "JSN-SR04T (waterproof, same interface)",
            "Sharp GP2Y0A21YK0F (IR distance, analog output, 10–80cm)",
        ],
        "availability": {
            "robu": "Robu.in — ₹40–80",
            "evelta": "Evelta.com — stocked",
            "amazon": "Amazon India — ₹30–80, packs of 5 ₹120–200",
            "local": "Very common — ₹25–60 at electronics shops",
        },
        "common_issues": [
            "ECHO pin outputs 5V pulse — use voltage divider for 3.3V MCUs (ESP32, Pico)",
            "Minimum range is 2cm — objects closer than 2cm give unreliable readings",
            "Soft or angled surfaces absorb/deflect ultrasound — false or missing readings",
            "Add 20–50ms delay between measurements — too-fast pinging causes echo interference",
            "Does not work well outdoors in wind — ultrasonic waves scatter",
        ],
    },

    "DS18B20": {
        "type": "Digital Temperature Sensor (1-Wire)",
        "description": (
            "Precision digital temperature sensor with 1-Wire interface. ±0.5°C accuracy. "
            "Available as bare TO-92 or waterproof probe with cable."
        ),
        "specs": [
            "Temperature range: −55°C to +125°C",
            "Accuracy: ±0.5°C (from −10°C to +85°C)",
            "Resolution: 9-bit to 12-bit (configurable)",
            "Interface: 1-Wire (Dallas protocol)",
            "Supply voltage: 3.0V – 5.5V",
            "Parasitic power mode available (2 wires only)",
        ],
        "alternatives": [
            "DHT22 (adds humidity, single-wire)",
            "TMP36 (analog output, simpler but less accurate)",
            "BME280 (I2C, adds humidity + pressure)",
            "MAX31855 (thermocouple interface, higher temp range)",
        ],
        "availability": {
            "robu": "Robu.in — TO-92 ₹60–100, waterproof probe ₹120–200",
            "evelta": "Evelta.com — both variants",
            "amazon": "Amazon India — waterproof probe ₹80–180",
            "local": "Electronics markets — TO-92 ₹50–80",
        },
        "common_issues": [
            "4.7kΩ pull-up resistor on data line is mandatory — without it, reads return 85.0°C or −127°C",
            "Multiple sensors on one bus (each has unique 64-bit ROM address) but total cable length limited to ~20m",
            "12-bit conversion takes 750ms — use 9-bit (93.75ms) for faster reads if ±0.5°C precision not needed",
            "Parasitic power mode unreliable above 100°C — use 3-wire mode for high temperatures",
        ],
    },

    "BMP280": {
        "type": "Barometric Pressure + Temperature Sensor",
        "description": (
            "Bosch digital barometric pressure sensor with temperature measurement. "
            "I2C or SPI interface. Used for altitude estimation and weather monitoring."
        ),
        "specs": [
            "Pressure range: 300 – 1100 hPa",
            "Pressure accuracy: ±1 hPa (±0.12 hPa relative)",
            "Temperature range: −40°C to +85°C",
            "Temperature accuracy: ±1°C",
            "Interface: I2C (0x76 or 0x77) or SPI",
            "Supply voltage: 1.71V – 3.6V",
        ],
        "alternatives": [
            "BME280 (same + humidity, slightly more expensive)",
            "BMP388 (newer, higher accuracy, better altitude)",
            "MS5611 (higher precision for altitude, SPI/I2C)",
            "LPS22HB (ST, ±0.025 hPa, waterproof versions available)",
        ],
        "availability": {
            "robu": "Robu.in — GY-BMP280 module, ₹100–180",
            "evelta": "Evelta.com — module stocked",
            "amazon": "Amazon India — ₹80–180",
            "local": "Electronics markets — ₹70–150",
        },
        "common_issues": [
            "I2C address is 0x76 by default — SDO pin pulled HIGH changes to 0x77",
            "Module may be BMP280 or BME280 — check if humidity register responds to identify",
            "Altitude estimation drifts with weather pressure changes — calibrate with known reference",
            "Do not expose sensor to direct airflow — causes noisy readings",
        ],
    },

    "LDR": {
        "type": "Light Dependent Resistor (Photoresistor)",
        "description": (
            "Passive analog sensor whose resistance decreases with increasing light intensity. "
            "Used in automatic lighting, day/night switches, and light-level monitoring."
        ),
        "specs": [
            "Dark resistance: 1MΩ – 10MΩ",
            "Light resistance: 1kΩ – 10kΩ (in bright light)",
            "Response time: ~20ms (rise), ~30ms (fall)",
            "Spectral peak: ~540nm (green light)",
            "Max voltage: 150V DC",
            "Package: through-hole disc, 5mm or 10mm diameter",
        ],
        "alternatives": [
            "BH1750 (digital lux sensor, I2C, precise)",
            "TEMT6000 (ambient light sensor, analog, more linear)",
            "TSL2561 (digital lux sensor, I2C, infrared + visible)",
            "Phototransistor (faster response, more linear)",
        ],
        "availability": {
            "robu": "Robu.in — packs of 10, ₹30–50",
            "evelta": "Evelta.com — individually stocked",
            "amazon": "Amazon India — packs of 20, ₹40–80",
            "local": "Cheapest component — ₹2–5 each",
        },
        "common_issues": [
            "Non-linear response — use lookup table or logarithmic scaling for lux estimation",
            "Slow response (~20ms) — not suitable for detecting fast light changes (use phototransistor)",
            "Voltage divider with 10kΩ gives good range for most MCU ADCs",
            "Sensitive to temperature — resistance changes slightly with ambient temperature",
        ],
    },

    # ═══════════════════════════════════════════════════════════════════════════
    # COMMUNICATION MODULES
    # ═══════════════════════════════════════════════════════════════════════════

    "MAX485": {
        "type": "RS-485 Transceiver",
        "description": (
            "Half-duplex RS-485 transceiver IC. Enables long-distance serial communication "
            "over twisted pair cables (up to 1200m). Used in industrial Modbus networks."
        ),
        "specs": [
            "Data rate: up to 2.5 Mbps",
            "Differential signalling: RS-485 standard",
            "Bus nodes: up to 32 unit loads",
            "Cable length: up to 1200m at 100kbps",
            "Supply voltage: 5V",
            "Package: DIP-8, SOP-8",
        ],
        "alternatives": [
            "MAX3485 (3.3V version)",
            "SN65HVD72 (TI, 3.3V, ESD-protected)",
            "SP3485 (MaxLinear, 3.3V, 10Mbps)",
            "ISO3082 (isolated RS-485, galvanic isolation)",
        ],
        "availability": {
            "robu": "Robu.in — IC or module, ₹30–60",
            "evelta": "Evelta.com — DIP-8 stocked",
            "amazon": "Amazon India — module ₹40–80",
            "local": "Electronics markets — ₹20–50",
        },
        "common_issues": [
            "Half-duplex: RE and DE pins must be toggled — DE=HIGH to transmit, DE=LOW to receive",
            "120Ω termination resistor needed at both ends of long cable runs",
            "A and B line labelling is inconsistent between manufacturers — test with scope",
            "Needs bias resistors (fail-safe): 560Ω from A to VCC and B to GND for idle-high state",
        ],
    },

    "HC-05": {
        "type": "Bluetooth Serial Module (Classic)",
        "description": (
            "Bluetooth 2.0 SPP (Serial Port Profile) module. Provides wireless UART link. "
            "Can operate as master or slave. AT commands for configuration."
        ),
        "specs": [
            "Bluetooth: v2.0 + EDR",
            "Profile: SPP (Serial Port Profile)",
            "Range: ~10m (Class 2)",
            "Baud rate: default 9600, configurable up to 1382400",
            "Supply voltage: 3.6V – 6V (module has regulator)",
            "Logic levels: 3.3V (RX pin is NOT 5V-tolerant on some boards)",
        ],
        "alternatives": [
            "HC-06 (slave-only, simpler, fewer AT commands)",
            "HM-10 (BLE 4.0, lower power, different protocol)",
            "ESP32 (built-in classic BT + BLE + WiFi)",
            "RN42 (Microchip, certified, more reliable)",
        ],
        "availability": {
            "robu": "Robu.in — ₹250–400",
            "evelta": "Evelta.com — stocked",
            "amazon": "Amazon India — ₹200–450",
            "local": "Electronics markets — ₹180–350",
        },
        "common_issues": [
            "Default baud rate is 9600 — must match in code or change via AT commands",
            "EN/KEY pin must be HIGH during AT command mode (hold button or jumper before power-on)",
            "RX pin is 3.3V on some boards — voltage divider needed when connecting to 5V Arduino TX",
            "Cannot do BLE (Bluetooth Low Energy) — use HM-10 or ESP32 for BLE applications",
            "Pairing password defaults to '1234' or '0000' — change in production for security",
        ],
    },

    "NRF24L01": {
        "type": "2.4GHz Wireless Transceiver Module",
        "description": (
            "Ultra-low-power 2.4GHz ISM band transceiver. SPI interface. "
            "Popular for wireless sensor networks, RC control, and inter-MCU communication."
        ),
        "specs": [
            "Frequency: 2.4GHz ISM band (125 selectable channels)",
            "Data rate: 250kbps / 1Mbps / 2Mbps",
            "Range: ~100m (with PA+LNA module: ~1km)",
            "TX power: up to 0dBm (with PA: up to +20dBm)",
            "Interface: SPI",
            "Supply voltage: 1.9V – 3.6V (3.3V typical)",
        ],
        "alternatives": [
            "HC-12 (433MHz, longer range, UART interface, simpler)",
            "LoRa SX1278 (long range ~10km, lower data rate)",
            "ESP-NOW (ESP32/ESP8266, WiFi-based, no router needed)",
            "CC1101 (sub-GHz, better penetration through walls)",
        ],
        "availability": {
            "robu": "Robu.in — ₹60–100 (basic), ₹150–250 (PA+LNA)",
            "evelta": "Evelta.com — both variants stocked",
            "amazon": "Amazon India — basic ₹50–100, PA+LNA ₹120–250",
            "local": "Electronics markets — ₹40–80 (basic module)",
        },
        "common_issues": [
            "3.3V ONLY — powering from 5V will destroy the module instantly",
            "Arduino 3.3V pin cannot supply enough current — add 10µF cap across VCC/GND of module",
            "SPI wiring must be exact — CE and CSN are separate from hardware SPI pins",
            "RF24 library required — default SPI speed may need reducing on long wires",
            "PA+LNA module needs external antenna — do NOT power on without antenna connected",
        ],
    },

    # ═══════════════════════════════════════════════════════════════════════════
    # LOGIC ICs
    # ═══════════════════════════════════════════════════════════════════════════

    "74HC595": {
        "type": "8-bit Shift Register (Serial-In, Parallel-Out)",
        "description": (
            "SIPO shift register with output latch. Expands MCU outputs: 3 pins → 8 outputs. "
            "Daisy-chainable for 16, 24, 32+ outputs. Core of LED matrix and segment display drivers."
        ),
        "specs": [
            "Outputs: 8 latched parallel outputs",
            "Interface: 3-wire SPI-like (SER, SRCLK, RCLK)",
            "Cascade: Qh' serial output for daisy-chaining",
            "Output current: ±6mA per pin (use transistors for LEDs)",
            "Supply voltage: 2V – 6V",
            "Package: DIP-16, SOP-16",
        ],
        "alternatives": [
            "74HC164 (shift register, no latch, simpler)",
            "MCP23017 (I2C, 16 GPIO, more flexible)",
            "PCF8574 (I2C, 8 GPIO, interrupt output)",
            "TLC5940 (16-channel PWM, constant-current LED driver)",
        ],
        "availability": {
            "robu": "Robu.in — ₹10–20 each",
            "evelta": "Evelta.com — individually stocked",
            "amazon": "Amazon India — packs of 10, ₹50–100",
            "local": "Very common — ₹5–15 each",
        },
        "common_issues": [
            "OE (pin 13) must be LOW for outputs to be enabled — tie to GND if not used",
            "SRCLR (pin 10) must be HIGH for normal operation — tie to VCC if not used",
            "Each output can only source/sink ~6mA — use ULN2003 or transistors for high-current loads",
            "Clock speed limited to ~25MHz at 5V — adequate for most MCU SPI speeds",
            "Daisy-chaining: connect Qh' of first chip to SER of next, share SRCLK and RCLK",
        ],
    },

    "74HC04": {
        "type": "Hex Inverter (NOT Gates)",
        "description": (
            "Six independent NOT gates in one package. CMOS logic family. "
            "Used for signal inversion, oscillator circuits, and logic level conversion."
        ),
        "specs": [
            "Gates: 6 independent NOT gates",
            "Propagation delay: ~7ns at 5V",
            "Output current: ±4mA per gate",
            "Supply voltage: 2V – 6V",
            "Input voltage: CMOS-compatible (30% VCC low, 70% VCC high)",
            "Package: DIP-14, SOP-14",
        ],
        "alternatives": [
            "74HC14 (hex Schmitt-trigger inverter, better noise immunity)",
            "74HC00 (quad 2-input NAND, can make inverter by tying inputs)",
            "CD4069 (CMOS hex inverter, wider voltage range 3–18V)",
            "SN74LVC1G04 (single inverter, SOT-23-5, tiny)",
        ],
        "availability": {
            "robu": "Robu.in — ₹8–15 each",
            "evelta": "Evelta.com — individually stocked",
            "amazon": "Amazon India — packs of 10, ₹50–80",
            "local": "Very common — ₹5–10 each",
        },
        "common_issues": [
            "Unused inputs must NOT float — tie to VCC or GND to prevent oscillation and excess current draw",
            "HC series inputs are CMOS — do not exceed VCC on any input pin",
            "Output current is limited (~4mA) — buffer with transistor for LED driving",
            "For crystal oscillators, use 74HC04 unbuffered or 74HCU04 — standard buffered inverter can oscillate erratically",
        ],
    },

    # ═══════════════════════════════════════════════════════════════════════════
    # OP-AMPS
    # ═══════════════════════════════════════════════════════════════════════════

    "TL072": {
        "type": "Dual JFET-Input Op-Amp",
        "description": (
            "Low-noise, JFET-input dual operational amplifier. Designed for audio applications. "
            "High input impedance, low distortion. Requires dual supply (±5V to ±18V)."
        ),
        "specs": [
            "Supply voltage: ±5V to ±18V (dual supply required)",
            "Input bias current: 30pA typical (JFET input)",
            "Slew rate: 13V/µs",
            "Gain-bandwidth: 3MHz",
            "Input noise: 18nV/√Hz",
            "THD+N: 0.003% typical (audio band)",
            "Package: DIP-8, SOP-8",
        ],
        "alternatives": [
            "TL074 (quad version, 4 op-amps in one package)",
            "NE5532 (bipolar input, lower noise for audio, but higher bias current)",
            "OPA2134 (FET input, audio-grade, Texas Instruments)",
            "LM358 (single supply, but higher noise, not ideal for audio)",
        ],
        "availability": {
            "robu": "Robu.in — ₹15–30 each",
            "evelta": "Evelta.com — individually stocked",
            "amazon": "Amazon India — packs of 5, ₹60–100",
            "local": "Electronics markets — ₹10–25 each",
        },
        "common_issues": [
            "REQUIRES dual supply (±V) — will NOT work on single supply like LM358",
            "Input common-mode range does not include negative rail — not rail-to-rail",
            "Output cannot swing to supply rails — limited to ~2V from each rail",
            "Phase reversal occurs if input exceeds common-mode range — add input clamp diodes",
        ],
    },

    "LM324": {
        "type": "Quad Operational Amplifier",
        "description": (
            "Quad op-amp designed for single-supply operation. Four independent op-amps "
            "in one DIP-14 package. Same family as LM358 (which is dual)."
        ),
        "specs": [
            "Op-amps: 4 independent channels",
            "Supply voltage: 3V – 32V (single) or ±1.5V – ±16V (dual)",
            "Input offset voltage: 2mV typical",
            "Gain-bandwidth: 1MHz",
            "Slew rate: 0.5V/µs",
            "Output current: 20mA source, 40mA sink",
            "Package: DIP-14, SOP-14",
        ],
        "alternatives": [
            "LM358 (dual, same specs, DIP-8)",
            "MCP6004 (rail-to-rail, 1MHz, 1.8V operation)",
            "TLV2374 (rail-to-rail, 3MHz, low power)",
            "LM348 (quad, similar specs, less common)",
        ],
        "availability": {
            "robu": "Robu.in — ₹10–20 each",
            "evelta": "Evelta.com — individually stocked",
            "amazon": "Amazon India — packs of 10, ₹60–100",
            "local": "Very common — ₹5–15 each",
        },
        "common_issues": [
            "Output cannot reach VCC — saturates at Vcc−1.5V; use rail-to-rail op-amp if needed",
            "0.5V/µs slew rate is slow — not for audio above 10kHz or fast signal processing",
            "Input cannot go below GND − 0.3V — exceeding this causes phase inversion",
            "Crossover distortion near 0V output on some loads — add slight bias or use class-A output stage",
        ],
    },

    # ═══════════════════════════════════════════════════════════════════════════
    # TRANSISTORS — Power
    # ═══════════════════════════════════════════════════════════════════════════

    "2N2222": {
        "type": "NPN Bipolar Junction Transistor (BJT)",
        "description": (
            "General-purpose NPN switching transistor. Higher current capability than BC547. "
            "Very common in both hobbyist and industrial circuits. TO-92 or TO-18 metal can."
        ),
        "specs": [
            "Collector-emitter voltage (Vceo): 40V",
            "Continuous collector current (Ic): 600mA (TO-92), 800mA (TO-18)",
            "DC current gain (hFE): 100 – 300",
            "Transition frequency (ft): 300MHz",
            "Power dissipation: 625mW (TO-92)",
            "Package: TO-92, TO-18 (metal can)",
        ],
        "alternatives": [
            "BC547 (lower current 100mA, lower noise)",
            "2N3904 (similar specs, more common in US designs)",
            "S8050 (higher current 700mA, Chinese origin, cheaper)",
            "PN2222A (plastic TO-92, same specs as TO-18 2N2222A)",
            "MMBT2222 (SOT-23 SMD version)",
        ],
        "availability": {
            "robu": "Robu.in — packs of 10, ₹30–50",
            "evelta": "Evelta.com — individually stocked",
            "amazon": "Amazon India — packs of 50, ₹100–150",
            "local": "Very common — ₹3–8 each",
        },
        "common_issues": [
            "TO-92 and TO-18 have DIFFERENT pinouts — verify with datasheet (EBC for TO-92, ECB for TO-18)",
            "600mA max Ic means relay driving is fine but motor driving may exceed it — use TIP31 or MOSFET",
            "Calculate base resistor for saturation: Rb ≤ (Vin − 0.7V) × hFE / Ic_load",
            "hFE drops significantly at high Ic — design for hFE=50 at 500mA, not datasheet max of 300",
        ],
    },

    "IRFZ44N": {
        "type": "N-Channel Power MOSFET",
        "description": (
            "Popular N-channel enhancement-mode MOSFET for high-current switching. "
            "49A drain current, 55V breakdown. TO-220 package. NOT logic-level — needs Vgs ≥ 10V."
        ),
        "specs": [
            "Drain-source voltage (Vds): 55V",
            "Continuous drain current (Id): 49A (at 25°C case)",
            "Rds(on): 17.5mΩ at Vgs=10V",
            "Gate threshold voltage (Vgs(th)): 2–4V",
            "Gate charge: 72nC",
            "Package: TO-220",
        ],
        "alternatives": [
            "IRLZ44N (logic-level gate, 5V drive OK)",
            "IRF540N (33A, 100V, similar to IRFZ44N)",
            "IRLB8721 (logic-level, 62A, 30V, very popular for Arduino)",
            "IRL3803 (logic-level, 140A, 30V, heavy duty)",
        ],
        "availability": {
            "robu": "Robu.in — ₹25–50 each",
            "evelta": "Evelta.com — stocked",
            "amazon": "Amazon India — packs of 5, ₹100–180",
            "local": "Electronics markets — ₹20–40 each",
        },
        "common_issues": [
            "NOT logic-level — needs Vgs ≥ 10V for full enhancement; 5V Arduino CANNOT drive directly",
            "Use IRLZ44N instead for 3.3V/5V MCU direct drive",
            "Gate is static-sensitive — handle with ESD precautions",
            "Always add 10kΩ gate-to-source pull-down resistor to prevent floating gate turn-on",
            "Heatsink required above ~10A continuous — thermal resistance junction-to-ambient is high",
        ],
    },

    "IRLZ44N": {
        "type": "N-Channel Logic-Level MOSFET",
        "description": (
            "Logic-level N-channel MOSFET designed for 5V gate drive. "
            "Can be driven directly from Arduino / ESP32 GPIO. TO-220 package."
        ),
        "specs": [
            "Drain-source voltage (Vds): 55V",
            "Continuous drain current (Id): 47A (at 25°C case)",
            "Rds(on): 22mΩ at Vgs=5V",
            "Gate threshold voltage (Vgs(th)): 1–2V",
            "Gate charge: 48nC",
            "Package: TO-220",
        ],
        "alternatives": [
            "IRLB8721 (logic-level, 62A, 30V, lower Rds(on))",
            "IRL540N (logic-level, 36A, 100V)",
            "IRF3205 (110A, 55V, but needs 10V gate drive)",
            "AO3400 (SOT-23, 5.7A, logic-level, SMD)",
        ],
        "availability": {
            "robu": "Robu.in — ₹30–60 each",
            "evelta": "Evelta.com — stocked",
            "amazon": "Amazon India — packs of 5, ₹120–200",
            "local": "Electronics markets — ₹25–50 each",
        },
        "common_issues": [
            "Logic-level means fully on at Vgs=5V — but Rds(on) is even lower at Vgs=10V",
            "3.3V drive partially turns on (Vgs(th)=1–2V) — works for light loads but not ideal",
            "Gate pull-down (10kΩ to GND) is essential to prevent floating during MCU boot",
            "Heatsink required above ~10A continuous — monitor case temperature",
        ],
    },

    "TIP31": {
        "type": "NPN Power Transistor (BJT)",
        "description": (
            "Medium-power NPN transistor in TO-220 package. Used for relay driving, "
            "motor control, and medium-current switching (up to 3A continuous)."
        ),
        "specs": [
            "Collector-emitter voltage (Vceo): 40V (TIP31A: 60V, TIP31C: 100V)",
            "Continuous collector current (Ic): 3A",
            "DC current gain (hFE): 25 – 50 (at Ic=3A)",
            "Power dissipation: 40W (with heatsink)",
            "Package: TO-220",
        ],
        "alternatives": [
            "TIP120 (Darlington, higher gain, higher saturation voltage)",
            "BD139 (2A, TO-126, smaller)",
            "2N2222 (lower current, 600mA, TO-92)",
            "IRFZ44N / IRLZ44N (MOSFET, lower losses for switching)",
        ],
        "availability": {
            "robu": "Robu.in — ₹15–25 each",
            "evelta": "Evelta.com — stocked",
            "amazon": "Amazon India — packs of 5, ₹50–80",
            "local": "Very common — ₹10–20 each",
        },
        "common_issues": [
            "hFE is low (25–50 at high current) — may need Darlington pair or high base drive",
            "Vce(sat) is ~1V at 3A — significant power loss for low-voltage loads",
            "Always add flyback diode (1N4007) across inductive loads (relays, motors)",
            "Heatsink needed above 1A continuous — use thermal compound",
        ],
    },

    # ═══════════════════════════════════════════════════════════════════════════
    # PASSIVE COMPONENTS & MISCELLANEOUS
    # ═══════════════════════════════════════════════════════════════════════════

    "1N4007": {
        "type": "General-Purpose Rectifier Diode",
        "description": (
            "Standard silicon rectifier diode. 1A forward current, 1000V reverse voltage. "
            "Used for rectification, flyback protection, and polarity protection."
        ),
        "specs": [
            "Maximum reverse voltage: 1000V",
            "Forward current: 1A continuous",
            "Forward voltage drop: ~1.1V at 1A",
            "Reverse recovery time: ~30µs (slow, not for high-frequency switching)",
            "Package: DO-41 (axial through-hole)",
        ],
        "alternatives": [
            "1N4148 (signal diode, fast switching, 100mA)",
            "1N5819 (Schottky, 1A, 40V, low drop ~0.4V, fast)",
            "UF4007 (ultra-fast recovery, 1A, 1000V, ~75ns)",
            "SS34 (Schottky, 3A, 40V, SMD)",
        ],
        "availability": {
            "robu": "Robu.in — packs of 50, ₹30–50",
            "evelta": "Evelta.com — bags of 25/50",
            "amazon": "Amazon India — packs of 100, ₹50–100",
            "local": "Everywhere — ₹1–2 each",
        },
        "common_issues": [
            "~30µs reverse recovery makes it unsuitable for PWM flyback at >10kHz — use UF4007 or Schottky",
            "1.1V forward drop means it wastes power — use Schottky (0.3–0.5V drop) for low-voltage circuits",
            "1A rating is for continuous — OK for relay coils but not for motor stall current",
            "Band marking indicates cathode (negative side) — install correctly for rectification",
        ],
    },

    "RELAY 5V": {
        "type": "Electromechanical Relay (5V Coil)",
        "description": (
            "Single-pole double-throw (SPDT) relay module. 5V coil drives contacts "
            "rated for 10A at 250V AC or 30V DC. Used for switching mains and high-current loads."
        ),
        "specs": [
            "Coil voltage: 5V DC",
            "Coil current: ~70mA",
            "Contact rating: 10A @ 250V AC, 10A @ 30V DC",
            "Contact type: SPDT (COM, NO, NC)",
            "Mechanical life: 10 million cycles",
            "Electrical life: 100,000 cycles at full load",
        ],
        "alternatives": [
            "SSR (Solid State Relay, no moving parts, faster, silent)",
            "TRIAC + optocoupler (for AC dimming, no mechanical contacts)",
            "MOSFET switch (for DC loads, faster, lower power consumption)",
            "Relay module with optocoupler (pre-built, includes flyback diode and driver)",
        ],
        "availability": {
            "robu": "Robu.in — 1-channel module ₹50–80, 4-channel ₹150–250",
            "evelta": "Evelta.com — stocked as modules",
            "amazon": "Amazon India — 1/2/4/8 channel modules ₹50–350",
            "local": "Very common — modules ₹40–70 each",
        },
        "common_issues": [
            "Coil draws ~70mA — CANNOT be driven directly from MCU GPIO (max ~20mA); use transistor or module",
            "Always add flyback diode (1N4007) across coil if driving bare relay with transistor",
            "Relay modules with optocoupler isolation need VCC AND JD-VCC jumper configured correctly",
            "Contact bounce lasts 5–10ms — debounce in software if sensing relay state",
            "Not suitable for fast switching — use SSR or MOSFET for PWM control",
        ],
    },

    "SERVO MOTOR SG90": {
        "type": "Micro Servo Motor",
        "description": (
            "9g micro servo with 180° rotation. PWM-controlled position (50Hz, 1–2ms pulse). "
            "Used in RC, robotics, pan-tilt cameras, and actuator projects."
        ),
        "specs": [
            "Weight: 9g",
            "Torque: 1.8 kg·cm at 4.8V",
            "Speed: 0.1s / 60° at 4.8V",
            "Rotation: 0° – 180° (controlled by PWM)",
            "Supply voltage: 4.8V – 6V",
            "PWM signal: 50Hz, 1ms (0°) to 2ms (180°)",
        ],
        "alternatives": [
            "MG90S (metal gear, more torque, same size)",
            "MG996R (larger, 11 kg·cm torque, standard size)",
            "DS3218 (25 kg·cm, waterproof, for heavy-duty use)",
            "28BYJ-48 (stepper motor, 360° continuous, with ULN2003 driver)",
        ],
        "availability": {
            "robu": "Robu.in — ₹80–120",
            "evelta": "Evelta.com — stocked",
            "amazon": "Amazon India — ₹60–130, packs of 4 ₹200–350",
            "local": "Very common — ₹50–100 each",
        },
        "common_issues": [
            "DO NOT power from Arduino 5V pin — stall current can be 500mA+; use external 5V supply",
            "Plastic gears strip easily under excessive load — upgrade to MG90S for mechanical projects",
            "Jitter/buzzing at rest if PWM signal is noisy — use hardware PWM timer, not software",
            "Full 180° range varies per unit — calibrate min/max pulse width (typically 544µs – 2400µs)",
        ],
    },

    "ULN2003": {
        "type": "Darlington Transistor Array (7-Channel)",
        "description": (
            "Seven Darlington transistor pairs with built-in flyback diodes. "
            "Sinks up to 500mA per channel. Perfect for driving relays, stepper motors (28BYJ-48), "
            "solenoids, and LED arrays from MCU GPIO."
        ),
        "specs": [
            "Channels: 7 independent Darlington pairs",
            "Output current: 500mA per channel (peak)",
            "Output voltage: up to 50V",
            "Input voltage: 5V TTL/CMOS compatible",
            "Built-in: clamp diodes for inductive load protection",
            "Package: DIP-16, SOP-16",
        ],
        "alternatives": [
            "ULN2803 (8 channels, octal version)",
            "TPIC6B595 (shift register + power FET, 8-channel, 150mA each)",
            "Individual MOSFETs (lower Rds(on), more efficient for single channels)",
            "L293D (H-bridge, bidirectional motor driving)",
        ],
        "availability": {
            "robu": "Robu.in — ₹12–25 each",
            "evelta": "Evelta.com — individually stocked",
            "amazon": "Amazon India — packs of 10, ₹60–100",
            "local": "Very common — ₹8–18 each",
        },
        "common_issues": [
            "Darlington saturation voltage is ~1.2V — load sees Vcc − 1.2V; significant for 5V loads",
            "500mA is peak — derate to 350mA for continuous operation per channel",
            "Total package current must not exceed 2.5A — if all 7 channels active, ~350mA each max",
            "Sinks current only (open collector output) — cannot source current; connect loads between VCC and output",
        ],
    },

    "OLED SSD1306": {
        "type": "OLED Display Module (0.96\" / 1.3\")",
        "description": (
            "Small monochrome OLED display with SSD1306 driver. I2C or SPI interface. "
            "128×64 or 128×32 resolution. Self-emitting pixels — no backlight needed."
        ),
        "specs": [
            "Resolution: 128×64 or 128×32 pixels",
            "Colors: monochrome (white, blue, or yellow+blue dual-color)",
            "Interface: I2C (0x3C or 0x3D) or SPI",
            "Supply voltage: 3.3V – 5V (module has regulator)",
            "Power consumption: ~20mA typical",
            "Size: 0.96\" or 1.3\" diagonal",
        ],
        "alternatives": [
            "Nokia 5110 / PCD8544 (84×48, SPI, cheaper, backlit)",
            "ST7735 TFT (1.8\", color, 128×160, SPI)",
            "ILI9341 TFT (2.4\" – 3.2\", color, 320×240, SPI/parallel)",
            "SH1106 OLED (1.3\", 128×64, slightly different driver)",
        ],
        "availability": {
            "robu": "Robu.in — ₹150–300 (0.96\" or 1.3\")",
            "evelta": "Evelta.com — stocked",
            "amazon": "Amazon India — ₹120–350",
            "local": "Electronics markets — ₹100–250",
        },
        "common_issues": [
            "I2C address is usually 0x3C — some modules use 0x3D; scan with I2C scanner sketch",
            "SSD1306 library uses ~1KB RAM for 128×64 frame buffer — tight on ATmega328P (2KB total SRAM)",
            "Long-term burn-in: static images left for hours can ghost — use screen savers or timeouts",
            "I2C update rate is slow (~100fps at 400kHz) — SPI version is much faster for animations",
        ],
    },
}
