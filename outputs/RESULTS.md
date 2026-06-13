# Query results


## Performance note — monthly revenue aggregation

Same query run twice: first **without** the purchase-date index, then **with** `idx_orders_purchase_ts` recreated.

**Without index on order_purchase_timestamp:** 419.615 ms

```
WindowAgg  (cost=50018.35..51116.73 rows=200 width=76) (actual time=382.850..415.406 rows=24 loops=1)
  Buffers: shared hit=7434, temp read=2743 written=2749
  ->  GroupAggregate  (cost=50018.35..51110.73 rows=200 width=44) (actual time=382.782..415.347 rows=24 loops=1)
        Group Key: ((date_trunc('month'::text, v_orders_enriched.order_purchase_timestamp))::date)
        Buffers: shared hit=7434, temp read=2743 written=2749
        ->  Sort  (cost=50018.35..50290.57 rows=108888 width=69) (actual time=382.769..405.655 rows=98199 loops=1)
              Sort Key: ((date_trunc('month'::text, v_orders_enriched.order_purchase_timestamp))::date), v_orders_enriched.order_id
              Sort Method: external merge  Disk: 5144kB
              Buffers: shared hit=7434, temp read=2743 written=2749
              ->  Subquery Scan on v_orders_enriched  (cost=23836.80..36439.02 rows=108888 width=69) (actual time=176.130..302.252 rows=98199 loops=1)
                    Buffers: shared hit=7431, temp read=2100 written=2104
                    ->  Finalize GroupAggregate  (cost=23836.80..34805.70 rows=108888 width=252) (actual time=176.118..290.733 rows=98199 loops=1)
                          Group Key: o.order_id, c.customer_unique_id, c.customer_state
                          Buffers: shared hit=7431, temp read=2100 written=2104
                          ->  Gather Merge  (cost=23836.80..32643.95 rows=64052 width=167) (actual time=176.111..238.792 rows=98445 loops=1)
                                Workers Planned: 1
                                Workers Launched: 1
                                Buffers: shared hit=7431, temp read=2100 written=2104
                                ->  Partial GroupAggregate  (cost=22836.79..24438.09 rows=64052 width=167) (actual time=172.150..204.080 rows=49222 loops=2)
                                      Group Key: o.order_id, c.customer_unique_id, c.customer_state
                                      Buffers: shared hit=7431, temp read=2100 written=2104
                                      ->  Sort  (cost=22836.79..22996.92 rows=64052 width=151) (actual time=172.137..180.149 rows=56216 loops=2)
                                            Sort Key: o.order_id, c.customer_unique_id, c.customer_state
                                            Sort Method: external merge  Disk: 8400kB
                                            Buffers: shared hit=7431, temp read=2100 written=2104
                                            Worker 0:  Sort Method: external merge  Disk: 8400kB
                                            ->  Parallel Hash Join  (cost=9167.23..12903.71 rows=64052 width=151) (actual time=89.452..139.630 rows=56216 loops=2)
                                                  Hash Cond: (o.customer_id = c.customer_id)
                                                  Buffers: shared hit=7374
                                                  ->  Parallel Hash Join  (cost=6402.10..9970.43 rows=64052 width=115) (actual time=65.377..96.158 rows=56216 loops=2)
                                                        Hash Cond: (oi.order_id = o.order_id)
                                                        Buffers: shared hit=5911
                                                        ->  Parallel Seq Scan on order_items oi  (cost=0.00..2948.13 rows=64913 width=48) (actual time=0.007..5.450 rows=56325 loops=2)
                                                              Buffers: shared hit=2299
                                                        ->  Parallel Hash  (cost=5680.61..5680.61 rows=57719 width=99) (actual time=65.023..65.027 rows=49242 loops=2)
                                                              Buckets: 131072  Batches: 1  Memory Usage: 14176kB
                                                              Buffers: shared hit=3612
                                                              ->  Parallel Hash Right Join  (cost=3261.67..5680.61 rows=57719 width=99) (actual time=24.655..46.725 rows=49242 loops=2)
                                                                    Hash Cond: (r.order_id = o.order_id)
                                                                    Buffers: shared hit=3612
                                                                    ->  Parallel Seq Scan on order_reviews r  (cost=0.00..2290.87 rows=48787 width=32) (actual time=0.016..4.553 rows=49205 loops=2)
                                                                          Buffers: shared hit=1803
                                                                    ->  Parallel Hash  (cost=2540.18..2540.18 rows=57719 width=99) (actual time=22.844..22.845 rows=49104 loops=2)
                                                                          Buckets: 131072  Batches: 1  Memory Usage: 14144kB
                                                                          Buffers: shared hit=1809
                                                                          ->  Parallel Seq Scan on orders o  (cost=0.00..2540.18 rows=57719 width=99) (actual time=0.016..7.886 rows=49104 loops=2)
                                                                                Filter: (order_status <> ALL ('{canceled,unavailable}'::text[]))
                                                                                Rows Removed by Filter: 617
                                                                                Buffers: shared hit=1809
                                                  ->  Parallel Hash  (cost=2033.95..2033.95 rows=58495 width=69) (actual time=22.943..22.943 rows=49720 loops=2)
                                                        Buckets: 131072  Batches: 1  Memory Usage: 11168kB
                                                        Buffers: shared hit=1449
                                                        ->  Parallel Seq Scan on customers c  (cost=0.00..2033.95 rows=58495 width=69) (actual time=0.009..7.753 rows=49720 loops=2)
                                                              Buffers: shared hit=1449
Planning:
  Buffers: shared hit=338 read=6 dirtied=1
Planning Time: 4.086 ms
Execution Time: 419.615 ms
```


**With index on order_purchase_timestamp:** 405.748 ms

```
WindowAgg  (cost=50018.35..51116.73 rows=200 width=76) (actual time=364.924..401.672 rows=24 loops=1)
  Buffers: shared hit=7431, temp read=2743 written=2749
  ->  GroupAggregate  (cost=50018.35..51110.73 rows=200 width=44) (actual time=364.856..401.616 rows=24 loops=1)
        Group Key: ((date_trunc('month'::text, v_orders_enriched.order_purchase_timestamp))::date)
        Buffers: shared hit=7431, temp read=2743 written=2749
        ->  Sort  (cost=50018.35..50290.57 rows=108888 width=69) (actual time=364.840..391.541 rows=98199 loops=1)
              Sort Key: ((date_trunc('month'::text, v_orders_enriched.order_purchase_timestamp))::date), v_orders_enriched.order_id
              Sort Method: external merge  Disk: 5144kB
              Buffers: shared hit=7431, temp read=2743 written=2749
              ->  Subquery Scan on v_orders_enriched  (cost=23836.80..36439.02 rows=108888 width=69) (actual time=154.252..287.637 rows=98199 loops=1)
                    Buffers: shared hit=7431, temp read=2100 written=2104
                    ->  Finalize GroupAggregate  (cost=23836.80..34805.70 rows=108888 width=252) (actual time=154.248..275.497 rows=98199 loops=1)
                          Group Key: o.order_id, c.customer_unique_id, c.customer_state
                          Buffers: shared hit=7431, temp read=2100 written=2104
                          ->  Gather Merge  (cost=23836.80..32643.95 rows=64052 width=167) (actual time=154.243..221.836 rows=98439 loops=1)
                                Workers Planned: 1
                                Workers Launched: 1
                                Buffers: shared hit=7431, temp read=2100 written=2104
                                ->  Partial GroupAggregate  (cost=22836.79..24438.09 rows=64052 width=167) (actual time=151.182..185.144 rows=49220 loops=2)
                                      Group Key: o.order_id, c.customer_unique_id, c.customer_state
                                      Buffers: shared hit=7431, temp read=2100 written=2104
                                      ->  Sort  (cost=22836.79..22996.92 rows=64052 width=151) (actual time=151.169..160.621 rows=56216 loops=2)
                                            Sort Key: o.order_id, c.customer_unique_id, c.customer_state
                                            Sort Method: external merge  Disk: 8544kB
                                            Buffers: shared hit=7431, temp read=2100 written=2104
                                            Worker 0:  Sort Method: external merge  Disk: 8256kB
                                            ->  Parallel Hash Join  (cost=9167.23..12903.71 rows=64052 width=151) (actual time=76.124..124.748 rows=56216 loops=2)
                                                  Hash Cond: (o.customer_id = c.customer_id)
                                                  Buffers: shared hit=7374
                                                  ->  Parallel Hash Join  (cost=6402.10..9970.43 rows=64052 width=115) (actual time=59.394..89.237 rows=56216 loops=2)
                                                        Hash Cond: (oi.order_id = o.order_id)
                                                        Buffers: shared hit=5911
                                                        ->  Parallel Seq Scan on order_items oi  (cost=0.00..2948.13 rows=64913 width=48) (actual time=0.007..3.977 rows=56325 loops=2)
                                                              Buffers: shared hit=2299
                                                        ->  Parallel Hash  (cost=5680.61..5680.61 rows=57719 width=99) (actual time=59.120..60.510 rows=49242 loops=2)
                                                              Buckets: 131072  Batches: 1  Memory Usage: 14176kB
                                                              Buffers: shared hit=3612
                                                              ->  Parallel Hash Right Join  (cost=3261.67..5680.61 rows=57719 width=99) (actual time=22.027..42.973 rows=49242 loops=2)
                                                                    Hash Cond: (r.order_id = o.order_id)
                                                                    Buffers: shared hit=3612
                                                                    ->  Parallel Seq Scan on order_reviews r  (cost=0.00..2290.87 rows=48787 width=32) (actual time=0.013..3.582 rows=49205 loops=2)
                                                                          Buffers: shared hit=1803
                                                                    ->  Parallel Hash  (cost=2540.18..2540.18 rows=57719 width=99) (actual time=20.094..20.095 rows=49104 loops=2)
                                                                          Buckets: 131072  Batches: 1  Memory Usage: 14112kB
                                                                          Buffers: shared hit=1809
                                                                          ->  Parallel Seq Scan on orders o  (cost=0.00..2540.18 rows=57719 width=99) (actual time=0.015..5.996 rows=49104 loops=2)
                                                                                Filter: (order_status <> ALL ('{canceled,unavailable}'::text[]))
                                                                                Rows Removed by Filter: 617
                                                                                Buffers: shared hit=1809
                                                  ->  Parallel Hash  (cost=2033.95..2033.95 rows=58495 width=69) (actual time=15.539..15.539 rows=49720 loops=2)
                                                        Buckets: 131072  Batches: 1  Memory Usage: 11200kB
                                                        Buffers: shared hit=1449
                                                        ->  Parallel Seq Scan on customers c  (cost=0.00..2033.95 rows=58495 width=69) (actual time=0.005..3.855 rows=49720 loops=2)
                                                              Buffers: shared hit=1449
Planning:
  Buffers: shared hit=47 read=1
Planning Time: 1.302 ms
Execution Time: 405.748 ms
```

## 01_monthly_revenue_trend.sql — Q1. Monthly revenue trend with month-over-month growth

| month      |          revenue |   orders |   mom_growth_pct |
|:-----------|-----------------:|---------:|-----------------:|
| 2016-09-01 |    207.86        |        2 |    nan           |
| 2016-10-01 |  44547.3         |      290 |  21331.4         |
| 2016-12-01 |     10.9         |        1 |   -100           |
| 2017-01-01 | 120582           |      787 |      1.10615e+06 |
| 2017-02-01 | 245169           |     1718 |    103.3         |
| 2017-03-01 | 368863           |     2617 |     50.5         |
| 2017-04-01 | 354207           |     2377 |     -4           |
| 2017-05-01 | 504181           |     3640 |     42.3         |
| 2017-06-01 | 431589           |     3205 |    -14.4         |
| 2017-07-01 | 493562           |     3946 |     14.4         |
| 2017-08-01 | 570872           |     4272 |     15.7         |
| 2017-09-01 | 623113           |     4227 |      9.2         |
| 2017-10-01 | 661890           |     4547 |      6.2         |
| 2017-11-01 |      1.00645e+06 |     7421 |     52.1         |
| 2017-12-01 | 743695           |     5618 |    -26.1         |
| 2018-01-01 | 948494           |     7187 |     27.5         |
| 2018-02-01 | 841888           |     6624 |    -11.2         |
| 2018-03-01 | 983205           |     7168 |     16.8         |
| 2018-04-01 | 994370           |     6919 |      1.1         |
| 2018-05-01 | 993127           |     6833 |     -0.1         |
| 2018-06-01 | 864059           |     6145 |    -13           |
| 2018-07-01 | 879074           |     6233 |      1.7         |
| 2018-08-01 | 848897           |     6421 |     -3.4         |
| 2018-09-01 |    145           |        1 |   -100           |



## 02_revenue_by_state.sql — Q2. Revenue by customer state (top 10)

| customer_state   |          revenue |   orders |   avg_order_value |
|:-----------------|-----------------:|---------:|------------------:|
| SP               |      5.89159e+06 |    41125 |            143.26 |
| RJ               |      2.12068e+06 |    12697 |            167.02 |
| MG               |      1.84674e+06 |    11496 |            160.64 |
| RS               | 879418           |     5415 |            162.4  |
| PR               | 796250           |     4982 |            159.83 |
| SC               | 609108           |     3599 |            169.24 |
| BA               | 607630           |     3344 |            181.71 |
| DF               | 351899           |     2120 |            165.99 |
| GO               | 342693           |     1998 |            171.52 |
| ES               | 323631           |     2018 |            160.37 |



## 03_delivery_performance.sql — Q3. On-time delivery rate overall and by state

| customer_state   |   orders |   on_time_pct |   avg_delivery_days |
|:-----------------|---------:|--------------:|--------------------:|
| RO               |      243 |          97.1 |                19.4 |
| AC               |       80 |          96.3 |                21   |
| AM               |      145 |          95.9 |                26.4 |
| AP               |       67 |          95.5 |                27.2 |
| PR               |     4923 |          95   |                12   |
| MG               |    11354 |          94.4 |                12   |
| SP               |    40494 |          94.1 |                 8.8 |
| MT               |      886 |          93.2 |                18.1 |
| DF               |     2080 |          92.9 |                13   |
| RS               |     5344 |          92.9 |                15.3 |
| GO               |     1957 |          91.8 |                15.6 |
| SC               |     3546 |          90.2 |                15   |
| RN               |      474 |          89.2 |                19.3 |
| PE               |     1593 |          89.2 |                18.4 |
| PB               |      517 |          89   |                20.4 |
| MS               |      701 |          88.4 |                15.6 |
| RR               |       41 |          87.8 |                29.4 |
| ES               |     1995 |          87.8 |                15.8 |
| PA               |      946 |          87.6 |                23.8 |
| TO               |      274 |          87.2 |                17.7 |
| RJ               |    12350 |          86.5 |                15.3 |
| BA               |     3256 |          86   |                19.3 |
| SE               |      335 |          84.8 |                21.5 |
| CE               |     1279 |          84.7 |                21.3 |
| PI               |      476 |          84   |                19.5 |
| MA               |      717 |          80.3 |                21.6 |
| AL               |      397 |          76.1 |                24.5 |



## 04_late_delivery_vs_reviews.sql — Q4. Late delivery impact on review scores

| delivery_bucket   |   orders |   avg_review_score |
|:------------------|---------:|-------------------:|
| Late              |     7623 |               2.57 |
| On time           |    87706 |               4.3  |



## 05_repeat_customer_rate.sql — Q5. Repeat customer rate overall and by first-order year

| cohort_year   |   customers |   repeat_customer_pct |
|:--------------|------------:|----------------------:|
| 2016-01-01    |         290 |                   4.5 |
| 2017-01-01    |       43025 |                   4.2 |
| 2018-01-01    |       51668 |                   2   |



## 06_top_order_months.sql — Q6. Top months by order volume

| month      |   orders |          revenue |
|:-----------|---------:|-----------------:|
| 2017-11-01 |     7421 |      1.17536e+06 |
| 2018-01-01 |     7187 |      1.10547e+06 |
| 2018-03-01 |     7168 |      1.15532e+06 |
| 2018-04-01 |     6919 |      1.1571e+06  |
| 2018-05-01 |     6833 |      1.146e+06   |
| 2018-02-01 |     6624 | 984196           |

