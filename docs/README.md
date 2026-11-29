# Documentation

Which files to use for your board is listed in [Find your files](../README.md#find-your-files) in the main README.

## Installing and updating

Read these in order if you start from scratch with an ISP programmer. If a bootloader is already installed, go straight to **Updating**.

| Document | When you need it |
|---|---|
| [Bootloader](bootloader.md) | Deciding whether to install the revENG312 bootloader, which baud-rate build to take, how to enter update mode |
| [Fuses](fuses.md) | Before any ISP session: fuse values per MCU, with or without bootloader |
| [Flashing with ISP](flashing_isp.md) | Installing the bootloader, or flashing the application without one |
| [Updating](updating.md) | Uploading a `.upg` through the bootloader (stock or revENG312) — no programmer needed |
| [Brown-out and memory corruption](brownout_memory_corruption.md) | Background: why brown-out detection should be enabled |

## Reference

| Document | Contents |
|---|---|
| [Reference Manual](reference_manual/README.md) | Operation, output behaviour, serial interface, control apps, module system, and all differences from the original firmware |
| [Memory Map](reference_manual/memory_map.md) | RAM and EEPROM locations accessible over serial |
| [Execute Commands](reference_manual/execute_commands.md) | Execute commands and simulated button presses |
| [Module Instruction Reference](reference_manual/module_opcode_reference.md) | Opcodes and rules for writing your own modules |
| [Upload tool](../tools/README.md) | All options of `fw-utils.py` |
