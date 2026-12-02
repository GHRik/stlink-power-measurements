# Current stress

Runs a continuous integer and SRAM workload on both RP2350 cores at the board profile's default clock. It does not configure GPIO outputs or add external loads. Current draw is not configurable to a fixed target in software; it depends on the board and its peripherals.

Select the `raspberrypico2W` board profile and upload `CurrentStress.ino`. The workload starts immediately and runs until reset or power-off. Use the same wiring and USB arrangement as the measurement setup, and stop the capture before disconnecting power.

This is a sustained-load reference, not a representative application workload. The measured current includes the Pico 2 W board and its onboard circuitry.
