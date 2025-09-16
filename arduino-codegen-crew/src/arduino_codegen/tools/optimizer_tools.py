#!/usr/bin/env python3
"""
Optimization tools for Arduino Code Generation Crew
Provides tools for optimizing Arduino code for memory, performance, and power efficiency
"""

from crewai_tools import tool
from typing import Dict, List, Any, Tuple
import re
import json


@tool("memory_optimizer")
def memory_optimizer(arduino_code: str, board_type: str = "arduino_uno") -> str:
    """
    Optimize Arduino code for memory usage (SRAM and Flash).

    Args:
        arduino_code: Arduino sketch code to optimize
        board_type: Target Arduino board type

    Returns:
        Optimized code with memory usage report
    """
    # Board memory specifications
    board_specs = {
        "arduino_uno": {"flash": 32768, "sram": 2048, "eeprom": 1024},
        "arduino_nano": {"flash": 32768, "sram": 2048, "eeprom": 1024},
        "arduino_mega": {"flash": 262144, "sram": 8192, "eeprom": 4096},
        "arduino_leonardo": {"flash": 32768, "sram": 2560, "eeprom": 1024},
        "esp32": {"flash": 4194304, "sram": 520192, "eeprom": 0}
    }

    specs = board_specs.get(board_type, board_specs["arduino_uno"])
    optimized_code = arduino_code
    optimizations_applied = []

    # 1. Optimize string literals (move to PROGMEM)
    string_pattern = r'Serial\.print(?:ln)?\s*\(\s*"([^"]+)"\s*\)'
    strings = re.findall(string_pattern, arduino_code)

    if strings and board_type.startswith("arduino"):
        progmem_strings = []
        for i, string in enumerate(strings):
            if len(string) > 10:  # Only optimize longer strings
                progmem_strings.append(f'const char string_{i}[] PROGMEM = "{string}";')

        if progmem_strings:
            # Add PROGMEM includes
            if "#include <avr/pgmspace.h>" not in optimized_code:
                optimized_code = "#include <avr/pgmspace.h>\n" + optimized_code

            # Add PROGMEM declarations before setup()
            setup_index = optimized_code.find("void setup()")
            if setup_index != -1:
                progmem_block = "\n// PROGMEM String Constants\n" + "\n".join(progmem_strings) + "\n\n"
                optimized_code = optimized_code[:setup_index] + progmem_block + optimized_code[setup_index:]

            optimizations_applied.append("Moved long strings to PROGMEM")

    # 2. Optimize global variables
    # Find global variable declarations
    global_vars = re.findall(r'^(int|long|float|double|byte|char)\s+(\w+)', optimized_code, re.MULTILINE)

    if global_vars:
        # Suggest using smaller data types
        optimizations = []
        for var_type, var_name in global_vars:
            if var_type == "int" and board_type.startswith("arduino"):
                optimizations.append(f"// Consider: byte {var_name}; if value range allows (0-255)")
            elif var_type == "long":
                optimizations.append(f"// Consider: int {var_name}; if value range allows (-32768 to 32767)")
            elif var_type == "double":
                optimizations.append(f"// Note: double is same as float on Arduino, use float {var_name};")

        if optimizations:
            comment_block = "\n// Memory Optimization Suggestions:\n" + "\n".join(optimizations) + "\n"
            optimized_code = comment_block + optimized_code
            optimizations_applied.append("Added variable optimization suggestions")

    # 3. Remove unnecessary includes
    includes = re.findall(r'#include\s*[<"]([^>"]+)[>"]', optimized_code)
    used_functions = optimized_code.lower()

    unused_includes = []
    for include in includes:
        if include == "Wire.h" and "wire." not in used_functions and "i2c" not in used_functions:
            unused_includes.append(include)
        elif include == "SPI.h" and "spi." not in used_functions:
            unused_includes.append(include)

    if unused_includes:
        for include in unused_includes:
            optimized_code = re.sub(rf'#include\s*[<"]{re.escape(include)}[>"]', f'// Removed unused: #include <{include}>', optimized_code)
        optimizations_applied.append(f"Removed {len(unused_includes)} unused includes")

    # 4. Optimize delay usage
    if "delay(" in optimized_code and "millis()" not in optimized_code:
        # Add non-blocking delay example
        millis_example = """
// Non-blocking delay example:
// unsigned long previousMillis = 0;
// const long interval = 1000;
//
// if (currentMillis - previousMillis >= interval) {
//     previousMillis = currentMillis;
//     // Your code here
// }
"""
        optimized_code = millis_example + optimized_code
        optimizations_applied.append("Added non-blocking delay pattern suggestion")

    # Generate optimization report
    estimated_flash = len(optimized_code) * 1.2  # Rough estimate
    estimated_sram = len(re.findall(r'(int|long|float|byte|char)\s+\w+', optimized_code)) * 4

    report = f"""
Memory Optimization Report for {board_type}
{'=' * 50}

Board Specifications:
- Flash Memory: {specs['flash']:,} bytes
- SRAM: {specs['sram']:,} bytes
- EEPROM: {specs['eeprom']:,} bytes

Memory Usage Estimates:
- Estimated Flash: {estimated_flash:.0f} bytes ({estimated_flash/specs['flash']*100:.1f}%)
- Estimated SRAM: {estimated_sram:.0f} bytes ({estimated_sram/specs['sram']*100:.1f}%)

Optimizations Applied:
"""
    for opt in optimizations_applied:
        report += f"- {opt}\n"

    if not optimizations_applied:
        report += "- No automatic optimizations applied\n"

    report += f"""
Memory Optimization Tips:
- Use 'byte' instead of 'int' for values 0-255
- Use 'const' for constants to store in Flash
- Use PROGMEM for large string/array constants
- Avoid String class, use char arrays instead
- Minimize global variables

Optimized Code:
{'=' * 20}
{optimized_code}
"""

    return report


@tool("performance_analyzer")
def performance_analyzer(arduino_code: str, board_type: str = "arduino_uno") -> str:
    """
    Analyze Arduino code performance and suggest optimizations.

    Args:
        arduino_code: Arduino sketch code to analyze
        board_type: Target Arduino board type

    Returns:
        Performance analysis report with optimization suggestions
    """
    # Board performance specifications (MHz)
    board_freq = {
        "arduino_uno": 16,
        "arduino_nano": 16,
        "arduino_mega": 16,
        "arduino_leonardo": 16,
        "esp32": 240,
        "esp8266": 80
    }

    freq = board_freq.get(board_type, 16)
    issues = []
    suggestions = []

    # 1. Analyze delay usage
    delays = re.findall(r'delay\((\d+)\)', arduino_code)
    if delays:
        total_delay = sum(int(d) for d in delays)
        issues.append(f"Blocking delays found: {len(delays)} calls, total {total_delay}ms")
        suggestions.append("Replace delay() with millis()-based timing for non-blocking code")

    # 2. Check for expensive operations in loop()
    loop_match = re.search(r'void\s+loop\s*\(\s*\)\s*\{(.*?)\n\}', arduino_code, re.DOTALL)
    if loop_match:
        loop_code = loop_match.group(1)

        # Check for expensive floating-point operations
        if re.search(r'(sin|cos|tan|sqrt|pow|log)\s*\(', loop_code):
            issues.append("Expensive math functions in loop()")
            suggestions.append("Cache math calculations or move to setup() if possible")

        # Check for Serial.print in loop without rate limiting
        if "Serial.print" in loop_code and "millis()" not in loop_code:
            issues.append("Serial output in loop() without rate limiting")
            suggestions.append("Add timing control for Serial output to avoid flooding")

        # Check for String concatenation
        if "+=" in loop_code and "String" in arduino_code:
            issues.append("String concatenation in loop()")
            suggestions.append("Use char arrays instead of String class for better performance")

    # 3. Analyze interrupt usage
    if "attachInterrupt" in arduino_code:
        # Check if ISR is too complex
        isr_functions = re.findall(r'void\s+(\w+)\s*\(\s*\)\s*\{[^}]*Serial|delay|millis', arduino_code)
        if isr_functions:
            issues.append("Complex operations in interrupt handlers")
            suggestions.append("Keep ISRs short - use flags and process in main loop")

    # 4. Check for inefficient pin operations
    digital_writes = len(re.findall(r'digitalWrite\s*\(', arduino_code))
    if digital_writes > 5:
        suggestions.append("Consider using direct port manipulation for faster pin operations")

    # 5. Analyze memory allocation
    if "new " in arduino_code or "malloc" in arduino_code:
        issues.append("Dynamic memory allocation detected")
        suggestions.append("Avoid dynamic allocation - use static arrays instead")

    # Performance score calculation
    score = 100
    score -= len(delays) * 10  # -10 for each delay
    score -= len(issues) * 5   # -5 for each issue
    score = max(0, score)

    # Generate report
    report = f"""
Performance Analysis Report for {board_type}
{'=' * 50}

Board Specifications:
- Clock Frequency: {freq} MHz
- Instruction Cycles: {freq * 1000000:,} per second

Performance Score: {score}/100

Issues Found ({len(issues)}):
"""
    for issue in issues:
        report += f"- ⚠️  {issue}\n"

    if not issues:
        report += "- ✅ No major performance issues detected\n"

    report += f"\nOptimization Suggestions ({len(suggestions)}):\n"
    for suggestion in suggestions:
        report += f"- 💡 {suggestion}\n"

    if not suggestions:
        report += "- ✅ Code appears well optimized\n"

    # Execution time estimates
    estimated_loop_time = 0.1  # Base loop overhead
    if delays:
        estimated_loop_time += sum(int(d) for d in delays)

    report += f"""
Performance Estimates:
- Loop execution time: ~{estimated_loop_time:.1f}ms
- Effective frequency: ~{1000/max(estimated_loop_time, 0.1):.1f} Hz
- CPU utilization: {'High' if estimated_loop_time > 10 else 'Low'}

Optimization Priorities:
1. Remove blocking delays
2. Optimize loop() function
3. Use efficient data types
4. Minimize Serial output
5. Cache expensive calculations
"""

    return report


@tool("code_minifier")
def code_minifier(arduino_code: str, preserve_comments: bool = False) -> str:
    """
    Minify Arduino code to reduce Flash memory usage.

    Args:
        arduino_code: Arduino sketch code to minify
        preserve_comments: Whether to preserve comments (default: False)

    Returns:
        Minified code with size reduction report
    """
    original_size = len(arduino_code)
    minified = arduino_code

    # 1. Remove comments (unless preserving)
    if not preserve_comments:
        # Remove single-line comments
        minified = re.sub(r'//.*?$', '', minified, flags=re.MULTILINE)
        # Remove multi-line comments
        minified = re.sub(r'/\*.*?\*/', '', minified, flags=re.DOTALL)

    # 2. Remove extra whitespace
    lines = minified.split('\n')
    cleaned_lines = []

    for line in lines:
        # Remove leading/trailing whitespace
        line = line.strip()
        # Skip empty lines
        if line:
            cleaned_lines.append(line)

    minified = '\n'.join(cleaned_lines)

    # 3. Compress variable names (be careful with Arduino keywords)
    # This is more conservative - only compress very long variable names
    arduino_keywords = {
        'setup', 'loop', 'pinMode', 'digitalWrite', 'digitalRead',
        'analogRead', 'analogWrite', 'Serial', 'delay', 'millis',
        'HIGH', 'LOW', 'INPUT', 'OUTPUT', 'INPUT_PULLUP'
    }

    # Find long variable names (>8 chars) that aren't keywords
    var_pattern = r'\b([a-zA-Z_][a-zA-Z0-9_]{8,})\b'
    long_vars = set(re.findall(var_pattern, minified))
    long_vars = long_vars - arduino_keywords

    # Create shorter names
    var_map = {}
    for i, var in enumerate(sorted(long_vars)):
        var_map[var] = f"v{i}"

    # Apply variable renaming
    for old_var, new_var in var_map.items():
        minified = re.sub(r'\b' + re.escape(old_var) + r'\b', new_var, minified)

    # 4. Remove unnecessary spaces around operators
    minified = re.sub(r'\s*([+\-*/=<>!&|])\s*', r'\1', minified)
    minified = re.sub(r'\s*([{}();,])\s*', r'\1', minified)

    # 5. Compress repeated patterns
    # Remove extra blank lines
    minified = re.sub(r'\n\s*\n', '\n', minified)

    final_size = len(minified)
    reduction = original_size - final_size
    reduction_percent = (reduction / original_size) * 100 if original_size > 0 else 0

    report = f"""
Code Minification Report
{'=' * 30}

Size Reduction:
- Original size: {original_size:,} bytes
- Minified size: {final_size:,} bytes
- Reduction: {reduction:,} bytes ({reduction_percent:.1f}%)

Optimizations Applied:
- Removed comments: {'No' if preserve_comments else 'Yes'}
- Compressed whitespace: Yes
- Shortened variable names: {len(var_map)} variables
- Removed empty lines: Yes

Variable Mapping:
"""
    for old_var, new_var in var_map.items():
        report += f"- {old_var} → {new_var}\n"

    if not var_map:
        report += "- No variables renamed\n"

    report += f"""
Flash Memory Impact:
- Estimated Flash savings: ~{reduction} bytes
- Percentage of Arduino Uno Flash: {reduction/32768*100:.2f}%

⚠️  Important Notes:
- Test thoroughly after minification
- Some debugging may be harder without comments
- Variable names are less readable

Minified Code:
{'=' * 20}
{minified}
"""

    return report


@tool("power_optimizer")
def power_optimizer(arduino_code: str, board_type: str = "arduino_uno") -> str:
    """
    Analyze and optimize Arduino code for power consumption.

    Args:
        arduino_code: Arduino sketch code to analyze
        board_type: Target Arduino board type

    Returns:
        Power optimization analysis and suggestions
    """
    power_suggestions = []
    current_features = []

    # Analyze power-consuming features
    if "Serial.begin" in arduino_code:
        current_features.append("Serial Communication (~20mA)")
        power_suggestions.append("Disable Serial in production to save ~20mA")

    if "digitalWrite" in arduino_code:
        current_features.append("Digital I/O")

    if "analogRead" in arduino_code:
        current_features.append("ADC operations (~1mA)")

    if "delay(" in arduino_code:
        delays = re.findall(r'delay\((\d+)\)', arduino_code)
        if delays:
            power_suggestions.append("Use sleep modes during delays to reduce power consumption")

    # Check for always-on components
    if re.search(r'digitalWrite\s*\([^,]+,\s*HIGH\s*\)', arduino_code):
        power_suggestions.append("Turn off LEDs/outputs when not needed")

    # Board-specific optimizations
    if board_type.startswith("arduino"):
        power_suggestions.extend([
            "Consider using watchdog timer for periodic wake-up",
            "Disable unused peripherals (ADC, timers, etc.)",
            "Use lower clock frequency if timing permits",
            "Remove power LED for ultra-low power applications"
        ])

    # Sleep mode suggestions
    sleep_modes = {
        "SLEEP_MODE_IDLE": "~15mA (timers running)",
        "SLEEP_MODE_ADC": "~6.5mA (ADC enabled)",
        "SLEEP_MODE_PWR_SAVE": "~1.5mA (Timer2 running)",
        "SLEEP_MODE_STANDBY": "~0.1mA (external interrupts)",
        "SLEEP_MODE_PWR_DOWN": "~0.01mA (external interrupts only)"
    }

    # Generate power optimization code example
    power_code_example = """
// Power Optimization Example
#include <avr/sleep.h>
#include <avr/power.h>

void enterSleepMode() {
    // Disable ADC
    ADCSRA = 0;

    // Disable digital input buffers on analog pins
    DIDR0 = 0x3F;  // Disable digital input on A0-A5

    // Set sleep mode
    set_sleep_mode(SLEEP_MODE_PWR_DOWN);

    // Enable sleep mode
    sleep_enable();

    // Enter sleep mode
    sleep_mode();

    // Program continues here after wake up
    sleep_disable();
}

void optimizeForLowPower() {
    // Disable unused peripherals
    power_adc_disable();
    power_spi_disable();
    power_timer0_disable();  // Careful: breaks delay()
    power_timer1_disable();
    power_timer2_disable();
    power_twi_disable();     // I2C
}
"""

    # Calculate estimated power consumption
    base_current = 20  # Base Arduino current (mA)
    if "Serial." in arduino_code:
        base_current += 20
    if "digitalWrite" in arduino_code:
        base_current += 5
    if "analogRead" in arduino_code:
        base_current += 1

    report = f"""
Power Optimization Analysis for {board_type}
{'=' * 50}

Current Power Profile:
- Estimated active current: ~{base_current}mA
- Features detected:
"""
    for feature in current_features:
        report += f"  - {feature}\n"

    if not current_features:
        report += "  - Basic digital I/O only\n"

    report += f"""
Available Sleep Modes:
"""
    for mode, consumption in sleep_modes.items():
        report += f"- {mode}: {consumption}\n"

    report += f"""
Power Optimization Suggestions:
"""
    for suggestion in power_suggestions:
        report += f"- 💡 {suggestion}\n"

    if not power_suggestions:
        report += "- ✅ Code appears power-optimized\n"

    report += f"""
Battery Life Estimates (rough):
- 9V battery (565mAh): ~{565/base_current:.1f} hours active
- AA batteries (2500mAh): ~{2500/base_current:.1f} hours active
- CR2032 (225mAh): ~{225/base_current:.1f} hours active

With sleep mode (95% duty cycle):
- Deep sleep average: ~{base_current*0.05 + 0.01*0.95:.2f}mA
- 9V battery life: ~{565/(base_current*0.05 + 0.01*0.95):.1f} hours
- AA battery life: ~{2500/(base_current*0.05 + 0.01*0.95):.1f} hours

Power Optimization Code:
{power_code_example}
"""

    return report


if __name__ == "__main__":
    # Test the optimization tools
    print("Testing Optimization Tools")
    print("=" * 50)

    # Test code for optimization
    test_code = '''
#include <Wire.h>
#include <SPI.h>

int sensorValue = 0;
long timestamp = 0;
String message = "Hello World";

void setup() {
    Serial.begin(9600);
    pinMode(13, OUTPUT);
}

void loop() {
    sensorValue = analogRead(A0);
    Serial.println("Sensor value: " + String(sensorValue));
    digitalWrite(13, HIGH);
    delay(1000);
    digitalWrite(13, LOW);
    delay(1000);
}
'''

    # Test memory optimizer
    memory_report = memory_optimizer(test_code, "arduino_uno")
    print("Memory Optimization:")
    print(memory_report[:500] + "...\n")
    print("=" * 50)

    # Test performance analyzer
    performance_report = performance_analyzer(test_code, "arduino_uno")
    print("Performance Analysis:")
    print(performance_report[:500] + "...\n")
    print("=" * 50)

    # Test power optimizer
    power_report = power_optimizer(test_code, "arduino_uno")
    print("Power Optimization:")
    print(power_report[:500] + "...\n")
    print("=" * 50)