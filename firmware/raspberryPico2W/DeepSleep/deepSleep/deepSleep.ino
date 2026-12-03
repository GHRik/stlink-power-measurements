#include <Arduino.h>
#include <WiFi.h>
#include "pico/cyw43_arch.h"
#include "hardware/xosc.h"
#include "hardware/clocks.h"
#include "hardware/pll.h"
#include "hardware/powman.h"
#include "hardware/vreg.h"
#include "hardware/structs/rosc.h"

void __not_in_flash_func(goToForeverSleep)() {
  // 1. Shutdown Wi-Fi stack and cut power to CYW43439 (WL_ON = GP23)
  WiFi.disconnect(true);
  WiFi.end();
  cyw43_arch_deinit();
  
  pinMode(23, OUTPUT);
  digitalWrite(23, LOW);

  // 2. Stop peripheral clocks
  clock_stop(clk_usb);
  clock_stop(clk_adc);
  clock_stop(clk_peri);
  clock_stop(clk_hstx);

  // 3. Switch system clocks to XOSC and turn off PLLs
  clock_configure(clk_ref,
                  CLOCKS_CLK_REF_CTRL_SRC_VALUE_XOSC_CLKSRC,
                  0,
                  12 * MHZ,
                  12 * MHZ);

  clock_configure(clk_sys,
                  CLOCKS_CLK_SYS_CTRL_SRC_VALUE_CLK_REF,
                  0,
                  12 * MHZ,
                  12 * MHZ);

  pll_deinit(pll_sys);
  pll_deinit(pll_usb);

  // 4. Disable Ring Oscillator (ROSC)
  rosc_hw->ctrl = (rosc_hw->ctrl & ~ROSC_CTRL_ENABLE_BITS) | (ROSC_CTRL_ENABLE_VALUE_DISABLE << ROSC_CTRL_ENABLE_LSB);

  // 5. Drop core voltage in low-power mode to 0.60V
  hw_write_masked(&powman_hw->vreg_lp_entry,
                  POWMAN_PASSWORD_BITS | ((uint32_t)VREG_VOLTAGE_0_60 << POWMAN_VREG_LP_ENTRY_VSEL_LSB),
                  POWMAN_PASSWORD_BITS | POWMAN_VREG_LP_ENTRY_VSEL_BITS);

  // 6. Power down SWCORE, XIP, SRAM0, and SRAM1 (deepest P1.7 state)
  powman_power_state off_state = POWMAN_POWER_STATE_NONE;
  off_state = powman_power_state_with_domain_off(off_state, POWMAN_POWER_DOMAIN_SWITCHED_CORE);
  off_state = powman_power_state_with_domain_off(off_state, POWMAN_POWER_DOMAIN_XIP_CACHE);
  off_state = powman_power_state_with_domain_off(off_state, POWMAN_POWER_DOMAIN_SRAM_BANK0);
  off_state = powman_power_state_with_domain_off(off_state, POWMAN_POWER_DOMAIN_SRAM_BANK1);

  // Clear wake-up sources so it stays asleep permanently
  powman_disable_all_wakeups();
  powman_set_power_state(off_state);

  // 7. Fallback DORMANT mode
  xosc_dormant();
}

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);

  // --- YOUR WORK BEFORE SLEEP ---
  digitalWrite(LED_BUILTIN, HIGH);
  delay(1000); // Keep LED on for 1 second
  digitalWrite(LED_BUILTIN, LOW);
  // ------------------------------

  // Enter true ultra-low-power permanent sleep
  goToForeverSleep();
}

void loop() {
  // Never reached
}
