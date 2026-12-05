# HIL batch measurements

HIL uploads a sketch to each configured device, then measures the devices one at a time through STLINK-V3PWR. USB hubs handle firmware connections; relay channels select the DUT powered by STLINK OUT.

[![HIL testbench](../../docs/images/testbench_annotated_landscape_eng.png)](../../docs/images/testbench_annotated_landscape_eng.png)

```mermaid
flowchart LR
    PC[PC] --> HUB1[Hub 1]
    HUB1 --> STLINK[STLINK-V3PWR]
    HUB1 --> RELAY[Relay controller]
    HUB1 --> HUB2[DUT USB hub]
    HUB2 -.->|USB upload| D1[DUT 1]
    HUB2 -.->|USB upload| D2[DUT 2]
    HUB2 -.->|USB upload| D3[DUT 3]
    STLINK ==>|OUT + GND| CONTACTS[Relay contacts]
    RELAY --> CONTACTS
    CONTACTS --> D1
    CONTACTS --> D2
    CONTACTS --> D3
```

Hub 1 is optional; without it, connect the STLINK, relay controller, and DUT USB hub to separate PC ports. Connect STLINK OUT to the DUT's supply input (NodeMCU: **3V3**; Pico 2 W: **VSYS**) and GND to GND. Only one DUT is connected to the measurement path at a time.

## Configure and run

Copy [`config.example.jsonc`](../cli/configuration/config.example.jsonc) to `src/cli/configuration/config.local.jsonc`. Edit the COM ports, hub serial, board profiles, sketches, and physical channel assignments. The example file documents each field; profiles are in [`board_profiles.json`](../cli/configuration/board_profiles.json).

Each `connected_boards` entry defines one DUT:

- `sketch` and `upload_profile` select its firmware and board.
- `com` is its upload COM port; `ykush_usb_port` is the physical hub socket (1-based).
- `relay` is its relay channel (0-based); assign a separate channel to each DUT.

From the repository root:

```powershell
python -m pip install -e .
stlink-hil --config src/cli/configuration/config.local.jsonc --dry-run
stlink-hil --config src/cli/configuration/config.local.jsonc
```

The sequence disables all relays, enables the configured USB ports, uploads each sketch, then disables that DUT's USB port. It disconnects the DUT USB hub from the PC before measurement, then enables each relay in turn and runs the normal STLINK capture. Relays are switched off during cleanup. Measurement settings are passed to `stlink-measure`; use `stlink-hil -h` for command options.

**During measurement:** follow the prompt to disconnect the DUT USB hub from the PC; leave the STLINK and relay controller connected. With VBUS-only hubs, USB data lines are not switched. The HIL setup does not provide USB data-line isolation.

Runs are saved under `results/automation_<timestamp>/`, including configuration, logs, and per-DUT STLINK sessions. For standalone capture, upload, and analysis commands, see the [CLI guide](../cli/README.md). For controller scripts, see the [controller guide](../controllers/README.md).
