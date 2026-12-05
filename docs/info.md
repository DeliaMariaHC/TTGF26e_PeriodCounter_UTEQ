## How it works

The UTEQ Digital Frequency and Period Counter is a 12-bit digital
period measurement circuit designed for the Tiny Tapeout GF180MCU
TTGF26e shuttle.

The circuit measures the time interval between consecutive rising
edges of an external digital signal using a reference clock.

The architecture consists of:

- A two-stage CDC synchronizer.
- A rising-edge detector.
- A 12-bit period counter.
- Period measurement output registers.
- Valid and overflow status flags.
- Counter saturation and overflow recovery logic.

The nominal reference clock frequency is 10 MHz, corresponding
to a clock period of 100 ns.

The measured period is expressed as the number of reference
clock cycles between consecutive rising edges.

The input signal period can be calculated as:

T = N / Fclk

The input signal frequency can be calculated externally as:

Fin = Fclk / N

Where:

- N is the measured period count.
- Fclk is the reference clock frequency.
- T is the measured signal period.
- Fin is the calculated input frequency.

The 12-bit output supports count values from 0 to 4095.
The valid flag indicates a valid measurement, while the overflow
flag indicates that the measurement range has been exceeded.

The design uses an active-low reset through the dedicated
Tiny Tapeout rst_n input.

## How to test

1. Apply a 10 MHz reference clock to the dedicated clk input.
2. Set ena high.
3. Assert rst_n low for several clock cycles.
4. Release reset by setting rst_n high.
5. Apply a digital square wave to ui[0].
6. Allow consecutive rising edges to be detected.
7. Observe the measured period and status flags.

The 12-bit measurement is distributed across the output pins:

- uo[7:0]: Period bits 7 through 0.
- uio[3:0]: Period bits 11 through 8.
- uio[4]: Valid flag.
- uio[5]: Overflow flag.

The expected period count for a stable input signal is:

| Input frequency | Expected count |
| --- | --- |
| 1 MHz | 10 |
| 500 kHz | 20 |
| 100 kHz | 100 |
| 10 kHz | 1000 |
| 5 kHz | 2000 |

Additional verification should include reset behavior,
counter saturation, overflow detection and recovery
after an out-of-range measurement.

## External hardware

- 10 MHz reference clock generator.
- Digital signal or function generator.
- Logic analyzer or microcontroller for reading the outputs.
- Tiny Tapeout demonstration board.

All external signals must comply with the electrical
requirements of the Tiny Tapeout GF180MCU interface.

## Authors

- Delia Maria Hurtado Castaneda
- Ruben Velazquez Hernandez

Universidad Tecnologica de Queretaro (UTEQ)

Mexico.

## Applications

- Digital frequency measurement.
- Period measurement.
- Industrial sensor instrumentation.
- Digital signal characterization.
- Embedded measurement systems.
- Semiconductor and microelectronics education.
