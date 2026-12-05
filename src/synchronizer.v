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

module synchronizer (
    input  wire clk,
    input  wire rst_n,
    input  wire signal_in,
    output wire rising_edge
);

    // Two-stage CDC synchronizer
    (* ASYNC_REG = "TRUE" *) reg sig_d1;
    (* ASYNC_REG = "TRUE" *) reg sig_d2;

    // Delayed synchronized signal
    reg sig_d3;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            sig_d1 <= 1'b0;
            sig_d2 <= 1'b0;
            sig_d3 <= 1'b0;
        end else begin
            sig_d1 <= signal_in;
            sig_d2 <= sig_d1;
            sig_d3 <= sig_d2;
        end
    end

    // Rising-edge detection after synchronization
    assign rising_edge = sig_d2 & ~sig_d3;

endmodule
