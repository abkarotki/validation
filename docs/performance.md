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

| scenario name | no validation | python func | validation | pydantic | jsonschema | fastjsonschema | cerberus | marshmallow | voluptuous |
|---------------|---------------|-------------|------------|----------|------------|----------------|----------|-------------|------------|
|     valid int |         0.484 |       1.000 |      8.591 |   11.097 |     47.548 |          4.053 | 2402.661 |     143.982 |      8.994 |
|   valid float |         0.337 |       1.000 |      4.931 |    6.545 |     25.182 |          2.494 | 1262.117 |      75.963 |     20.223 |
|  invalid type |         0.085 |       1.000 |      3.440 |    4.157 |     15.229 |          3.573 |  343.888 |      25.626 |      9.084 |

Nanoseconds per call:

| scenario name | no validation | python func | validation | pydantic | jsonschema | fastjsonschema | cerberus | marshmallow | voluptuous |
|---------------|---------------|-------------|------------|----------|------------|----------------|----------|-------------|------------|
|     valid int |            52 |          56 |        481 |      621 |       2663 |            227 |   134548 |        8063 |        504 |
|   valid float |            53 |         105 |        518 |      688 |       2646 |            262 |   132637 |        7983 |       2125 |
|  invalid type |            54 |         579 |       1991 |     2406 |       8816 |           2069 |   199083 |       14835 |       5259 |

## Check "is a titled string with a defined length"

Ratio to the plain Python function (less is better):

|  scenario name | no validation | python func | validation | pydantic | jsonschema | fastjsonschema | cerberus | marshmallow | voluptuous |
|----------------|---------------|-------------|------------|----------|------------|----------------|----------|-------------|------------|
|   valid string |         0.110 |       1.000 |      5.360 |    1.573 |     14.759 |          1.434 |  378.567 |      19.928 |      3.391 |
|   invalid type |         0.094 |       1.000 |      3.894 |    2.460 |     16.569 |          4.044 |  448.440 |      23.538 |      7.256 |
| invalid length |         0.090 |       1.000 |      6.909 |    2.425 |     18.764 |          3.904 |  434.567 |      33.770 |      8.916 |
|  invalid regex |         0.061 |       1.000 |      5.909 |    1.699 |     15.099 |          3.237 |  283.552 |      21.015 |      6.632 |

Nanoseconds per call:

|  scenario name | no validation | python func | validation | pydantic | jsonschema | fastjsonschema | cerberus | marshmallow | voluptuous |
|----------------|---------------|-------------|------------|----------|------------|----------------|----------|-------------|------------|
|   valid string |            53 |         430 |       2302 |      676 |       6339 |            616 |   162600 |        8559 |       1456 |
|   invalid type |            52 |         504 |       1963 |     1240 |       8352 |           2039 |   226054 |       11865 |       3658 |
| invalid length |            53 |         534 |       3688 |     1295 |      10015 |           2084 |   231956 |       18025 |       4759 |
|  invalid regex |            53 |         813 |       4802 |     1380 |      12270 |           2630 |   230420 |       17077 |       5389 |

## Check a "list of dicts with the personal data"

Ratio to the plain Python function (less is better):

|       scenario name | no validation | python func | validation | pydantic | jsonschema | fastjsonschema | cerberus | marshmallow | voluptuous |
|---------------------|---------------|-------------|------------|----------|------------|----------------|----------|-------------|------------|
| valid list of dicts |         0.013 |       1.000 |      7.753 |    0.689 |     41.111 |          2.932 |  173.857 |      23.122 |     10.360 |
|        invalid type |         0.091 |       1.000 |      6.650 |    4.318 |     16.009 |          5.588 |  629.380 |      22.653 |      7.024 |
|      invalid length |         0.094 |       1.000 |      8.277 |    4.828 |    209.954 |          5.780 | 1181.081 |     141.070 |      9.151 |
|   invalid last item |         0.012 |       1.000 |      9.284 |    0.869 |     44.615 |          4.333 |  236.508 |      29.878 |     13.747 |

Nanoseconds per call:

|       scenario name | no validation | python func | validation | pydantic | jsonschema | fastjsonschema | cerberus | marshmallow | voluptuous |
|---------------------|---------------|-------------|------------|----------|------------|----------------|----------|-------------|------------|
| valid list of dicts |            54 |        4160 |      32254 |     2866 |     171027 |          12197 |   723262 |       96191 |      43099 |
|        invalid type |            53 |         528 |       3510 |     2279 |       8450 |           2949 |   332229 |       11958 |       3708 |
|      invalid length |            54 |         518 |       4285 |     2500 |     108699 |           2992 |   611477 |       73036 |       4738 |
|   invalid last item |            54 |        4379 |      40654 |     3805 |     195367 |          18973 |  1035669 |      130836 |      60199 |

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
- **Other Pythons.** One run each on 3.14.4 and 3.15.3 on the same host:
  the order of the libraries and the ratios agree with 3.13 within a few
  percent, and `validation` is 2-10% faster in nanoseconds.

The scenarios are in `performance_testing/`; `make perf` runs them and
installs the libraries they compare with. The tables come from one run on the
machine above: run `make perf` for the numbers of yours, and keep the host
quiet while it runs.
