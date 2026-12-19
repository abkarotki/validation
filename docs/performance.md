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
|            valid int |         0.449 |       1.000 |      2.820 |    8.969 |     41.188 |          3.565 | 2076.652 |     124.931 |      7.760 |
|          valid float |         0.332 |       1.000 |      2.029 |    6.071 |     24.818 |          2.501 | 1237.949 |      74.606 |     19.567 |
|         invalid type |         0.084 |       1.000 |      1.441 |    4.100 |     15.298 |          3.490 |  344.286 |      25.775 |      9.067 |

Nanoseconds per call:

|        scenario name | no validation | python func | validation | pydantic | jsonschema | fastjsonschema | cerberus | marshmallow | voluptuous |
|----------------------|---------------|-------------|------------|----------|------------|----------------|----------|-------------|------------|
|            valid int |            53 |          65 |        182 |      579 |       2658 |            230 |   133999 |        8061 |        501 |
|          valid float |            53 |         107 |        218 |      653 |       2667 |            269 |   133049 |        8018 |       2103 |
|         invalid type |            53 |         582 |        839 |     2387 |       8908 |           2032 |   200463 |       15008 |       5280 |

## Check "is a titled string with a defined length"

Ratio to the plain Python function (less is better):

|        scenario name | no validation | python func | validation | pydantic | jsonschema | fastjsonschema | cerberus | marshmallow | voluptuous |
|----------------------|---------------|-------------|------------|----------|------------|----------------|----------|-------------|------------|
|         valid string |         0.106 |       1.000 |      2.702 |    1.440 |     14.478 |          1.418 |  366.153 |      19.337 |      3.347 |
|         invalid type |         0.095 |       1.000 |      2.278 |    2.381 |     16.512 |          4.080 |  447.469 |      23.884 |      7.174 |
|       invalid length |         0.088 |       1.000 |      2.507 |    2.287 |     17.988 |          3.880 |  424.026 |      33.397 |      8.773 |
|        invalid regex |         0.059 |       1.000 |      2.226 |    1.567 |     14.498 |          3.132 |  276.686 |      20.474 |      6.438 |

Nanoseconds per call:

|        scenario name | no validation | python func | validation | pydantic | jsonschema | fastjsonschema | cerberus | marshmallow | voluptuous |
|----------------------|---------------|-------------|------------|----------|------------|----------------|----------|-------------|------------|
|         valid string |            53 |         443 |       1197 |      638 |       6416 |            628 |   162278 |        8570 |       1483 |
|         invalid type |            52 |         503 |       1145 |     1197 |       8301 |           2051 |   224955 |       12007 |       3607 |
|       invalid length |            53 |         546 |       1368 |     1248 |       9816 |           2117 |   231379 |       18224 |       4787 |
|        invalid regex |            52 |         833 |       1855 |     1306 |      12084 |           2610 |   230615 |       17065 |       5366 |

## Check a "list of dicts with the personal data"

Ratio to the plain Python function (less is better):

|        scenario name | no validation | python func | validation | pydantic | jsonschema | fastjsonschema | cerberus | marshmallow | voluptuous |
|----------------------|---------------|-------------|------------|----------|------------|----------------|----------|-------------|------------|
|  valid list of dicts |         0.013 |       1.000 |      4.124 |    0.694 |     40.069 |          2.930 |  174.936 |      22.102 |     10.303 |
|         invalid type |         0.093 |       1.000 |      2.241 |    4.356 |     16.272 |          5.700 |  644.097 |      23.475 |      7.034 |
|       invalid length |         0.097 |       1.000 |      2.561 |    4.826 |    209.395 |          5.877 | 1206.752 |     140.051 |      9.200 |
|    invalid last item |         0.012 |       1.000 |      4.429 |    0.889 |     44.663 |          4.385 |  239.202 |      29.631 |     13.890 |

Nanoseconds per call:

|        scenario name | no validation | python func | validation | pydantic | jsonschema | fastjsonschema | cerberus | marshmallow | voluptuous |
|----------------------|---------------|-------------|------------|----------|------------|----------------|----------|-------------|------------|
|  valid list of dicts |            54 |        4199 |      17316 |     2913 |     168238 |          12300 |   734508 |       92799 |      43258 |
|         invalid type |            53 |         515 |       1153 |     2241 |       8372 |           2933 |   331399 |       12078 |       3619 |
|       invalid length |            55 |         515 |       1319 |     2485 |     107807 |           3026 |   621299 |       72105 |       4736 |
|    invalid last item |            54 |        4359 |      19307 |     3875 |     194702 |          19117 |  1042766 |      129172 |      60551 |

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
  3.15.3 on the same host: `validation` is 4-15% faster in nanoseconds than
  on 3.13 on 3.14 and 0-11% faster on 3.15 (the integer and float checks on
  3.15 are the same within noise), while pydantic and fastjsonschema stay
  within 10% of their 3.13 numbers.

The scenarios are in `performance_testing/`; `make perf` runs them and
installs the libraries they compare with. The tables come from one run on the
machine above: run `make perf` for the numbers of yours, and keep the host
quiet while it runs.
