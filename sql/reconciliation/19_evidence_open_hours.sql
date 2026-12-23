-- EVIDENCE: the swaps of one pool and one UTC day, each with its two USD values, to look
-- inside the days that stay open after the revaluation of 18_evidence_revaluation_placebo.sql.
--
-- Same definitions as there: the reference tick is the centred 21-swap median, displaced is
-- more than {ticks:UInt32} ticks from it, `usd` is the stablecoin leg at 1 USD and `adjusted`
-- values the other leg at the reference tick when the swap is displaced.
-- {pool:String}, {day:Date}; {stable_is_0:UInt8}, {stable_dec:UInt8}: the pool's stablecoin leg.

WITH
    swaps AS
    (
        SELECT
            block_timestamp, block_number, log_index, lower(hex(sender)) AS sender_hex,
            amount0 > 0                                           AS token0_in,
            tick                                                  AS end_tick,
            lagInFrame(tick, 1, tick) OVER previous               AS start_tick,
            quantileExact(0.5)(tick) OVER around                  AS reference_tick,
            toFloat64(abs(amount0))                               AS a0,
            toFloat64(abs(amount1))                               AS a1
        FROM raw_swaps
        WHERE pool_address = {pool:String}
          AND toDate(block_timestamp, 'UTC') BETWEEN {day:Date} - 1 AND {day:Date} + 1
        WINDOW
            previous AS (ORDER BY block_number, log_index ROWS BETWEEN 1 PRECEDING AND CURRENT ROW),
            around   AS (ORDER BY block_number, log_index ROWS BETWEEN 10 PRECEDING AND 10 FOLLOWING)
    )
SELECT
    toHour(block_timestamp, 'UTC')                                                AS hour,
    block_number,
    log_index,
    sender_hex                                                                    AS sender,
    token0_in,
    if({stable_is_0:UInt8} = 1, a0, a1) / pow(10, {stable_dec:UInt8})             AS usd,
    greatest(abs(start_tick - reference_tick), abs(end_tick - reference_tick)) > {ticks:UInt32}
                                                                                  AS displaced,
    if(displaced,
       if({stable_is_0:UInt8} = 1, a1 / pow(1.0001, reference_tick), a0 * pow(1.0001, reference_tick))
           / pow(10, {stable_dec:UInt8}),
       usd)                                                                       AS adjusted
FROM swaps
WHERE toDate(block_timestamp, 'UTC') = {day:Date}
ORDER BY block_number, log_index
