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

module period_counter (
    input  wire        clk,
    input  wire        rst_n,
    input  wire        rising_edge,
    output reg  [11:0] period,
    output reg         valid,
    output reg         overflow
);

    // Internal counter and control flags
    reg [11:0] cnt;
    reg        saturated;
    reg        first_edge;

    always @(posedge clk or negedge rst_n) begin

        if (!rst_n) begin

            cnt        <= 12'd0;
            period     <= 12'd0;
            valid      <= 1'b0;
            overflow   <= 1'b0;
            saturated  <= 1'b0;
            first_edge <= 1'b1;

        end else begin

            if (rising_edge) begin

                if (first_edge) begin

                    // First edge starts the measurement.
                    // Clear any previous timeout condition.
                    first_edge <= 1'b0;
                    cnt        <= 12'd1;
                    saturated  <= 1'b0;
                    overflow   <= 1'b0;
                    valid      <= 1'b0;

                end else begin

                    // Capture the measured period.
                    period    <= cnt;
                    valid     <= 1'b1;
                    overflow  <= saturated;

                    // Start the next measurement.
                    saturated <= 1'b0;
                    cnt       <= 12'd1;

                end

            end else begin

                // Saturating counter prevents wrap-around.
                if (cnt == 12'hFFF) begin

                    saturated <= 1'b1;
                    overflow  <= 1'b1;

                end else begin

                    cnt <= cnt + 12'd1;

                end

            end

        end

    end

endmodule
