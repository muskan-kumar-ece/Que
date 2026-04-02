"""
Rule Engine — keyword-based pre-checks applied BEFORE the AI call.

Rules detect common component patterns and inject additional checks /
warnings into the final response, supplementing AI output with
deterministic, fast checks that don't need AI to figure out.
"""


def get_rule_based_checks(components: str, description: str = "") -> list[dict]:
    """
    Scans component list and description for known keywords.
    Returns a list of check dicts in the same format as the AI's "checks" list:
      { "step": str, "expected_result": str }

    Rules are additive — all matching rules are returned.
    """
    checks = []
    text = (components + " " + description).lower()

    # --- LED polarity ---
    if "led" in text:
        checks.append({
            "step": "[Rule] Verify LED polarity — anode (longer leg / marked +) must connect to the higher potential side",
            "expected_result": "If reversed, zero current flows and LED stays dark; flipping it should make it light immediately"
        })

    # --- Missing ground ---
    if any(kw in text for kw in ["no ground", "ground missing", "without ground", "missing gnd", "no gnd"]):
        checks.append({
            "step": "[Rule] A common GND reference is missing — connect all power rail negatives and signal references to a single GND point",
            "expected_result": "Voltage measurements become stable; signals have a valid reference; circuit operates normally"
        })

    # --- LiPo / Li-ion battery ---
    if any(kw in text for kw in ["lipo", "lithium", "li-ion", "li-poly", "18650"]):
        checks.append({
            "step": "[Rule] Measure battery terminal voltage under load with a multimeter — LiPo range is 3.0 V (empty) to 4.2 V (full)",
            "expected_result": "Voltage stays above 3.3 V under load; below 3.0 V the BMS may cut off or cause brownout"
        })

    # --- Electrolytic capacitor polarity ---
    if any(kw in text for kw in ["electrolytic", "capacitor", " cap ", "100uf", "470uf", "1000uf"]):
        checks.append({
            "step": "[Rule] Verify electrolytic capacitor polarity — the stripe / negative leg must connect to GND or the lower-potential rail",
            "expected_result": "No bulging top or leakage; a reversed electrolytic cap can fail violently under power"
        })

    # --- Crystal / oscillator ---
    if any(kw in text for kw in ["crystal", "oscillator", "xtal", "resonator"]):
        checks.append({
            "step": "[Rule] Check crystal load capacitors (typically 12–22 pF to GND on each pin); probe oscillator output with oscilloscope",
            "expected_result": "Clean waveform at rated crystal frequency; missing or wrong load caps cause no-start or frequency drift"
        })

    # --- Voltage regulator ---
    if any(kw in text for kw in ["regulator", "ldo", "7805", "7812", "ams1117", "lm317", "buck", "boost"]):
        checks.append({
            "step": "[Rule] Measure regulator VIN and VOUT with multimeter; LDO requires VIN ≥ VOUT + dropout voltage (typically 0.5–1.5 V)",
            "expected_result": "VOUT matches rated voltage ±2%; if VIN is too low, output will sag or regulator will drop out"
        })

    # --- MOSFET / BJT ---
    if any(kw in text for kw in ["mosfet", "transistor", "bjt", "n-channel", "p-channel", "npn", "pnp"]):
        checks.append({
            "step": "[Rule] Measure gate/base drive voltage — MOSFET needs VGS above threshold (check datasheet, often 2–4 V for logic-level); BJT needs VBE ≈ 0.6–0.7 V",
            "expected_result": "VGS > Vth for enhancement-mode MOSFET; VBE ≈ 0.65 V for silicon BJT in active region"
        })

    # --- I2C / SDA / SCL ---
    if any(kw in text for kw in ["i2c", "sda", "scl", "i²c"]):
        checks.append({
            "step": "[Rule] Check I2C pull-up resistors on SDA and SCL lines (typically 4.7 kΩ to VCC); measure idle line voltage",
            "expected_result": "Both SDA and SCL should read VCC (high) when idle; missing pull-ups cause lines to float and communication fails"
        })

    # --- SPI ---
    if any(kw in text for kw in ["spi", "mosi", "miso", "sclk", "chip select", " cs ", " nss "]):
        checks.append({
            "step": "[Rule] Confirm SPI chip-select (CS/SS) is driven LOW during the transaction and returns HIGH afterwards",
            "expected_result": "CS goes LOW before first clock edge and HIGH after last bit; incorrect CS timing causes partial or no data transfer"
        })

    return checks


def get_rule_based_risks(components: str, description: str = "") -> list[dict]:
    """
    Returns a list of rule-based risk entries to merge into the /analyze response.
    Each entry matches the AI's "risks" list format:
      { "title": str, "severity": str, "description": str, "affected_components": str }
    """
    risks = []
    text = (components + " " + description).lower()

    if "led" in text and "resistor" not in text:
        risks.append({
            "title": "[Rule] LED without current-limiting resistor",
            "severity": "high",
            "description": "Connecting an LED directly to a voltage source with no series resistor will exceed its forward-current rating and destroy it immediately.",
            "affected_components": "LED"
        })

    if any(kw in text for kw in ["lipo", "lithium", "li-ion"]) and "protection" not in text and "bms" not in text:
        risks.append({
            "title": "[Rule] LiPo battery without protection circuit",
            "severity": "critical",
            "description": "Unprotected LiPo cells can over-discharge (permanent damage) or over-charge (thermal runaway / fire). A BMS or protection IC is required.",
            "affected_components": "LiPo / Li-ion battery"
        })

    if "mains" in text or "230v" in text or "120v" in text or "ac line" in text:
        risks.append({
            "title": "[Rule] Mains / AC line voltage present",
            "severity": "critical",
            "description": "Mains voltage (120/230 V AC) is lethal. Adequate creepage/clearance, fusing, and insulation are mandatory. Never probe live mains without proper isolation.",
            "affected_components": "AC-connected components"
        })

    return risks
