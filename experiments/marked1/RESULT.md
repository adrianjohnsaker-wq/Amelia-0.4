# MARKED-1 result: drawn back, does not deepen

Registered at commit c405f95. The first attempt was stopped by a 10-minute
command limit after 24 of 36 runs, before anything was written; the complete run
used the same code and inputs. Numbers in `results/`.

RETURN (share of steps on the zone she most visited the tick before):

| arm | all | first half | second half |
|---|---:|---:|---:|
| marked | 0.288 | 0.282 | 0.293 |
| yoked | 0.265 | 0.262 | 0.267 |
| ignores | 0.242 | 0.232 | 0.251 |

| paired difference | mean | 95% CI | units above 0 |
|---|---:|---|---:|
| marked - yoked | +0.023 | 0.009 to 0.037 | 8 of 12 |
| marked - ignores | +0.046 | 0.034 to 0.058 | 12 of 12 |
| growth, marked - yoked | +0.007 | -0.024 to 0.038 | 6 of 12 |

- DRAWN BACK: yes. DEEPENS: no.
- Zone entropy and time in locked recovery were about the same in marked and
  yoked.
- The yoked zone differed from her own previous-tick zone in 59% of ticks.

## Reading
A world that follows her pulls her back a little. This is expected if arrivals
simply push her toward the zone they peak on; nothing here shows that she learned
the coupling. One day per unit, one starting state.
