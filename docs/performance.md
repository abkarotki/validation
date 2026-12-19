# Performance

How fast the library is, compared with other tools:
- [pydantic](https://docs.pydantic.dev/latest/)
- [jsonschema](https://python-jsonschema.readthedocs.io/en/stable/)
- [fastjsonschema](https://horejsek.github.io/python-fastjsonschema/)
- [marshmallow](https://marshmallow.readthedocs.io/en/latest/)
- [voluptuous](https://github.com/alecthomas/voluptuous)
- [cerberus](https://docs.python-cerberus.org/)


## Check "is a number, int or float"

Ratio to the plain Python function (less is better):

|        scenario name | no validation | python func | validation | pydantic | jsonschema | fastjsonschema | cerberus | marshmallow | voluptuous |
|----------------------|---------------|-------------|------------|----------|------------|----------------|----------|-------------|------------|
|            valid int |         0.485 |       1.000 |      6.361 |   10.451 |     48.869 |          4.086 | 2403.127 |     144.585 |      8.898 |
|          valid float |         0.336 |       1.000 |      3.786 |    6.142 |     25.418 |          2.521 | 1257.563 |      75.820 |     20.108 |
|         invalid type |         0.084 |       1.000 |      1.893 |    4.128 |     14.981 |          3.583 |  341.965 |      25.625 |      8.974 |

Nanoseconds per call:

|        scenario name | no validation | python func | validation | pydantic | jsonschema | fastjsonschema | cerberus | marshmallow | voluptuous |
|----------------------|---------------|-------------|------------|----------|------------|----------------|----------|-------------|------------|
|            valid int |            52 |          56 |        354 |      582 |       2723 |            228 |   133889 |        8055 |        496 |
|          valid float |            53 |         105 |        399 |      647 |       2676 |            265 |   132379 |        7981 |       2117 |
|         invalid type |            53 |         581 |       1100 |     2399 |       8708 |           2083 |   198771 |       14895 |       5216 |

## Check "is a titled string with a defined length"

Ratio to the plain Python function (less is better):

|        scenario name | no validation | python func | validation | pydantic | jsonschema | fastjsonschema | cerberus | marshmallow | voluptuous |
|----------------------|---------------|-------------|------------|----------|------------|----------------|----------|-------------|------------|
|         valid string |         0.108 |       1.000 |      3.648 |    1.442 |     14.517 |          1.384 |  368.613 |      19.493 |      3.337 |
|         invalid type |         0.096 |       1.000 |      2.153 |    2.453 |     16.618 |          4.168 |  452.801 |      24.130 |      7.320 |
|       invalid length |         0.089 |       1.000 |      3.057 |    2.379 |     18.267 |          3.916 |  428.953 |      33.205 |      8.828 |
|        invalid regex |         0.061 |       1.000 |      2.901 |    1.665 |     14.671 |          3.183 |  278.963 |      20.697 |      6.562 |

Nanoseconds per call:

|        scenario name | no validation | python func | validation | pydantic | jsonschema | fastjsonschema | cerberus | marshmallow | voluptuous |
|----------------------|---------------|-------------|------------|----------|------------|----------------|----------|-------------|------------|
|         valid string |            53 |         441 |       1608 |      636 |       6399 |            610 |   162482 |        8592 |       1471 |
|         invalid type |            53 |         497 |       1071 |     1220 |       8267 |           2074 |   225258 |       12004 |       3642 |
|       invalid length |            53 |         538 |       1644 |     1279 |       9824 |           2106 |   230683 |       17857 |       4748 |
|        invalid regex |            53 |         821 |       2382 |     1367 |      12044 |           2613 |   229019 |       16991 |       5387 |

## Check a "list of dicts with the personal data"

Ratio to the plain Python function (less is better):

|        scenario name | no validation | python func | validation | pydantic | jsonschema | fastjsonschema | cerberus | marshmallow | voluptuous |
|----------------------|---------------|-------------|------------|----------|------------|----------------|----------|-------------|------------|
|  valid list of dicts |         0.013 |       1.000 |      5.293 |    0.681 |     42.402 |          2.919 |  174.814 |      22.307 |     10.400 |
|         invalid type |         0.091 |       1.000 |      2.818 |    4.276 |     15.765 |          5.615 |  628.543 |      22.741 |      6.975 |
|       invalid length |         0.092 |       1.000 |      3.598 |    4.628 |    204.074 |          5.599 | 1139.071 |     135.016 |      8.806 |
|    invalid last item |         0.013 |       1.000 |      5.779 |    0.905 |     47.028 |          4.440 |  242.717 |      30.963 |     14.256 |

Nanoseconds per call:

|        scenario name | no validation | python func | validation | pydantic | jsonschema | fastjsonschema | cerberus | marshmallow | voluptuous |
|----------------------|---------------|-------------|------------|----------|------------|----------------|----------|-------------|------------|
|  valid list of dicts |            54 |        4158 |      22008 |     2831 |     176320 |          12137 |   726935 |       92761 |      43246 |
|         invalid type |            53 |         525 |       1480 |     2246 |       8281 |           2949 |   330140 |       11945 |       3664 |
|       invalid length |            54 |         536 |       1927 |     2479 |     109301 |           2999 |   610078 |       72313 |       4717 |
|    invalid last item |            54 |        4228 |      24433 |     3825 |     198825 |          18773 |  1026170 |      130906 |      60271 |

## How it is measured

- **Ratio.** The cost of a check divided by the cost of a plain Python
  function that does the same, both with the loop subtracted
  (`python func` is 1.000). For a cheap check the plain function costs tens
  of nanoseconds, so its ratios are large for slow libraries (cerberus,
  marshmallow); read the nanoseconds table beside them.
- **`no validation`** is the loop itself, an empty function called in the
  same loop: its ratio is the overhead that was subtracted from the rest,
  its nanoseconds are what one iteration costs.
- **Batches.** A clock is read once per batch of 2000 calls, not around every
  call. The batches of the libraries run round after round (7 rounds, the
  order rotated, 500 calls of warm-up first) and the fastest batch of each
  library is kept. The garbage collector is off while a row runs.
- **Same task.** Every library gets the same check (the same pattern, size
  bounds, required keys), built once. The verdict of every library on the
  sample is checked before the timing. pydantic runs in strict mode over a
  `TypeAdapter`, without model instances. Failures stop at the first error in
  `validation`, the plain function and jsonschema, while pydantic, cerberus,
  marshmallow and voluptuous collect every error, so the invalid rows are not
  a measure of the same work.
- **Machine.** AMD Ryzen 5 5500U, Linux 7.0, Python 3.13.18, boost off and
  the cores on the `performance` preference, the run pinned to one core
  (`taskset -c 5`). pydantic 2.14.4, jsonschema 4.26.0, fastjsonschema
  2.22.3, cerberus 1.3.8, marshmallow 4.4.0, voluptuous 0.16.0.
- **Other Pythons.** The tables are 3.13 only. One run each on 3.14.4 and
  3.15.3 on the same host, taken before the validator call was shortened,
  agreed with 3.13 on the order of the libraries and on the ratios within a
  few percent, and `validation` was 2-10% faster in nanoseconds.

The scenarios are in `performance_testing/`; `make perf` runs them and
installs the libraries they compare with. The tables come from one run on the
machine above: run `make perf` for the numbers of yours, and keep the host
quiet while it runs.
