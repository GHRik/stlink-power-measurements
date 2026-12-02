// Sustained CPU and SRAM workload for Raspberry Pi Pico 2 / Pico 2 W.
// Uses both RP2350 cores at the board profile's default clock frequency.

#include <Arduino.h>

namespace {
constexpr size_t kWords = 256;
volatile uint32_t core0State = 0x12345678u;
volatile uint32_t core1State = 0x87654321u;
uint32_t core0Buffer[kWords];
uint32_t core1Buffer[kWords];

inline uint32_t advance(uint32_t value) {
  value ^= value << 13;
  value ^= value >> 17;
  value ^= value << 5;
  return value * 0x9E3779B9u + 0x7F4A7C15u;
}

void stressStep(volatile uint32_t &state, uint32_t *buffer, size_t &index) {
  uint32_t value = state;

  // Keep both integer arithmetic and SRAM traffic active.
  for (unsigned i = 0; i < 256; ++i) {
    value = advance(value);
    buffer[index] = value;
    value ^= buffer[(index + 113) & (kWords - 1)];
    index = (index + 1) & (kWords - 1);
  }
  state = value;
}

size_t core0Index = 0;
size_t core1Index = 0;
}  // namespace

void setup() {}

void loop() { stressStep(core0State, core0Buffer, core0Index); }

// Arduino-Pico runs setup1()/loop1() on the second RP2350 core.
void setup1() {}

void loop1() { stressStep(core1State, core1Buffer, core1Index); }
