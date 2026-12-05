
# SPDX-FileCopyrightText: 2024 Tiny Tapeout
# SPDX-License-Identifier: Apache-2.0
#
# UTEQ Digital Frequency and Period Counter
# Tiny Tapeout GF180MCU - TTGF26e
#
# Authors:
# Delia Maria Hurtado Castaneda
# Ruben Velazquez Hernandez
#
# Universidad Tecnologica de Queretaro

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, Timer


CLOCK_PERIOD_NS = 100
MAX_PERIOD = 4095


# --------------------------------------------------
# Helper functions
# --------------------------------------------------

async def cycles(dut, n):
    for _ in range(n):
        await FallingEdge(dut.clk)


def read_period(dut):
    low = int(dut.uo_out.value)
    high = int(dut.uio_out.value) & 0x0F
    return (high << 8) | low


def read_valid(dut):
    return (int(dut.uio_out.value) >> 4) & 1


def read_overflow(dut):
    return (int(dut.uio_out.value) >> 5) & 1


async def reset_dut(dut):
    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0

    await cycles(dut, 10)

    dut.rst_n.value = 1

    await cycles(dut, 5)


async def initialize(dut):
    clock = Clock(
        dut.clk,
        CLOCK_PERIOD_NS,
        unit="ns"
    )

    cocotb.start_soon(clock.start())

    await reset_dut(dut)


async def pulse(dut, period_cycles):
    high_cycles = period_cycles // 2
    low_cycles = period_cycles - high_cycles

    dut.ui_in.value = 1
    await cycles(dut, high_cycles)

    dut.ui_in.value = 0
    await cycles(dut, low_cycles)


async def measure_period(dut, period_cycles):
    for _ in range(3):
        await pulse(dut, period_cycles)

    return read_period(dut)


# --------------------------------------------------
# TEST 01: Reset and output configuration
# --------------------------------------------------

@cocotb.test()
async def test_reset(dut):

    await initialize(dut)

    assert read_period(dut) == 0
    assert read_valid(dut) == 0
    assert read_overflow(dut) == 0

    assert int(dut.uio_oe.value) == 0x3F

    dut._log.info("PASS: Reset and output configuration")


# --------------------------------------------------
# TEST 02: First rising edge
# --------------------------------------------------

@cocotb.test()
async def test_first_edge(dut):

    await initialize(dut)

    await pulse(dut, 20)

    assert read_valid(dut) == 0
    assert read_overflow(dut) == 0

    dut._log.info("PASS: First edge starts measurement")


# --------------------------------------------------
# TEST 03: Multiple input frequencies
# --------------------------------------------------

@cocotb.test()
async def test_frequency_measurements(dut):

    await initialize(dut)

    test_cases = [
        (10,   1000000),
        (100,   100000),
        (1000,   10000),
        (2000,    5000),
    ]

    for expected, frequency in test_cases:

        await reset_dut(dut)

        measured = await measure_period(dut, expected)

        dut._log.info(
            f"Frequency: {frequency} Hz, "
            f"Expected: {expected}, "
            f"Measured: {measured}"
        )

        assert measured == expected, (
            f"Expected {expected}, got {measured}"
        )

        assert read_valid(dut) == 1
        assert read_overflow(dut) == 0


# --------------------------------------------------
# TEST 04: Maximum valid period
# --------------------------------------------------

@cocotb.test()
async def test_maximum_period(dut):

    await initialize(dut)

    await pulse(dut, MAX_PERIOD)

    # Second rising edge captures the period.
    dut.ui_in.value = 1
    await cycles(dut, 8)

    measured = read_period(dut)

    assert measured == MAX_PERIOD, (
        f"Expected 4095, got {measured}"
    )

    assert read_valid(dut) == 1
    assert read_overflow(dut) == 0

    dut._log.info("PASS: Maximum valid period")


# --------------------------------------------------
# TEST 05: Overflow boundary
# --------------------------------------------------

@cocotb.test()
async def test_overflow(dut):

    await initialize(dut)

    await pulse(dut, 4096)

    dut.ui_in.value = 1
    await cycles(dut, 8)

    assert read_period(dut) == MAX_PERIOD
    assert read_valid(dut) == 1
    assert read_overflow(dut) == 1

    dut._log.info("PASS: Overflow at 4096 cycles")


# --------------------------------------------------
# TEST 06: Missing input signal
# --------------------------------------------------

@cocotb.test()
async def test_missing_signal(dut):

    await initialize(dut)

    dut.ui_in.value = 0

    await cycles(dut, 4200)

    assert read_overflow(dut) == 1
    assert read_valid(dut) == 0

    dut._log.info("PASS: Missing signal detected")


# --------------------------------------------------
# TEST 07: Recovery after overflow
# --------------------------------------------------

@cocotb.test()
async def test_overflow_recovery(dut):

    await initialize(dut)

    await pulse(dut, 4200)

    # Capture the saturated measurement.
    await pulse(dut, 100)

    assert read_overflow(dut) == 1

    # Capture a new valid measurement.
    await pulse(dut, 100)

    assert read_period(dut) == 100
    assert read_valid(dut) == 1
    assert read_overflow(dut) == 0

    dut._log.info("PASS: Recovery after overflow")


# --------------------------------------------------
# TEST 08: Asynchronous input signal
# --------------------------------------------------

@cocotb.test()
async def test_asynchronous_input(dut):

    await initialize(dut)

    # Period = 1035 ns, or 10.35 reference cycles.
    await Timer(23, unit="ns")

    for _ in range(8):

        dut.ui_in.value = 1
        await Timer(500, unit="ns")

        dut.ui_in.value = 0
        await Timer(535, unit="ns")

        if read_valid(dut):
            measured = read_period(dut)

            assert measured in (10, 11), (
                f"Unexpected asynchronous period: {measured}"
            )

    assert read_valid(dut) == 1
    assert read_overflow(dut) == 0

    dut._log.info("PASS: Asynchronous input measurement")


# --------------------------------------------------
# TEST 09: Reset during measurement
# --------------------------------------------------

@cocotb.test()
async def test_reset_during_measurement(dut):

    await initialize(dut)

    await measure_period(dut, 100)

    assert read_valid(dut) == 1

    await reset_dut(dut)

    assert read_period(dut) == 0
    assert read_valid(dut) == 0
    assert read_overflow(dut) == 0

    dut._log.info("PASS: Reset during measurement")


# --------------------------------------------------
# TEST 10: First edge after initial timeout
# --------------------------------------------------

@cocotb.test()
async def test_initial_timeout_recovery(dut):

    await initialize(dut)

    await cycles(dut, 4200)

    assert read_overflow(dut) == 1

    await pulse(dut, 100)

    assert read_valid(dut) == 0
    assert read_overflow(dut) == 0

    await pulse(dut, 100)

    assert read_period(dut) == 100
    assert read_valid(dut) == 1
    assert read_overflow(dut) == 0

    dut._log.info("PASS: Initial timeout recovery")
