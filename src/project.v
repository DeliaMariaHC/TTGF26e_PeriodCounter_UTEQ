/*
 * UTEQ Digital Frequency and Period Counter
 * Tiny Tapeout GF180MCU - TTGF26e
 *
 * Authors:
 * Delia Maria Hurtado Castaneda
 * Ruben Velazquez Hernandez
 *
 * Universidad Tecnologica de Queretaro
 * SPDX-License-Identifier: Apache-2.0
 */

`default_nettype none

module tt_um_period_counter_uteq (
    input  wire [7:0] ui_in,
    output wire [7:0] uo_out,
    input  wire [7:0] uio_in,
    output wire [7:0] uio_out,
    output wire [7:0] uio_oe,
    input  wire       ena,
    input  wire       clk,
    input  wire       rst_n
);

    // Internal signals
    wire        rising_edge;
    wire [11:0] period;
    wire        valid;
    wire        overflow;

    // Input synchronizer and rising-edge detector
    synchronizer u_sync (
        .clk         (clk),
        .rst_n       (rst_n),
        .signal_in   (ui_in[0]),
        .rising_edge (rising_edge)
    );

    // 12-bit period measurement
    period_counter u_counter (
        .clk         (clk),
        .rst_n       (rst_n),
        .rising_edge (rising_edge),
        .period      (period),
        .valid       (valid),
        .overflow    (overflow)
    );

    // Dedicated outputs: period bits 0 to 7
    assign uo_out = period[7:0];

    // Bidirectional outputs:
    // uio[3:0] = period bits 8 to 11
    // uio[4]   = valid
    // uio[5]   = overflow
    // uio[7:6] = unused
    assign uio_out = {
        2'b00,
        overflow,
        valid,
        period[11:8]
    };

    // Enable uio[5:0] as outputs
    assign uio_oe = 8'b00111111;

    // Unused inputs
    wire _unused = &{
        ena,
        ui_in[7:1],
        uio_in,
        1'b0
    };

endmodule
