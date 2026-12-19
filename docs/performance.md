# Performance

How fast the library is, compared with other tools:
- [pydantic](https://docs.pydantic.dev/latest/)
- [jsonschema](https://python-jsonschema.readthedocs.io/en/stable/)
- [fastjsonschema](https://horejsek.github.io/python-fastjsonschema/)
- [marshmallow](https://marshmallow.readthedocs.io/en/latest/)
- [voluptuous](https://github.com/alecthomas/voluptuous)
- [cerberus](https://docs.python-cerberus.org/)


## Check "is a number, int or float"
Results:

|        scenario name | no validation | python func | validation | pydantic | jsonschema | fastjsonschema | cerberus | marshmallow | voluptuous |
|----------------------|---------------|-------------|------------|----------|------------|----------------|----------|-------------|------------|
|            valid int |         0.519 |       1.000 |      2.807 |    3.826 |     14.295 |          1.642 |  311.935 |     102.126 |      3.655 |
|          valid float |         0.558 |       1.000 |      2.730 |    4.174 |     13.331 |          1.493 |  272.959 |      89.666 |     10.057 |
|         invalid type |         0.288 |       1.000 |      2.940 |    3.874 |     14.578 |          3.226 |  168.496 |      54.690 |      8.013 |

## Check "is a titled string with a defined length"
Results:

|        scenario name | no validation | python func | validation | pydantic | jsonschema | fastjsonschema | cerberus | marshmallow | voluptuous |
|----------------------|---------------|-------------|------------|----------|------------|----------------|----------|-------------|------------|
|         valid string |         0.246 |       1.000 |      3.582 |    3.740 |     11.285 |          1.407 |  160.305 |      44.834 |      3.300 |
|         invalid type |         0.290 |       1.000 |      3.140 |    3.570 |     14.971 |          3.444 |  203.182 |      53.610 |      6.462 |
|       invalid length |         0.255 |       1.000 |      4.458 |    3.105 |     13.784 |          3.132 |  175.661 |      54.365 |      7.015 |
|        invalid regex |         0.190 |       1.000 |      3.960 |    2.397 |     11.786 |          2.718 |  128.163 |      37.192 |      5.689 |


## Check a "list of dicts with the personal data"
Results:

|        scenario name | no validation | python func | validation | pydantic | jsonschema | fastjsonschema | cerberus | marshmallow | voluptuous |
|----------------------|---------------|-------------|------------|----------|------------|----------------|----------|-------------|------------|
|  valid list of dicts |         0.059 |       1.000 |      6.460 |    2.402 |     30.735 |          2.099 |  123.987 |      39.512 |      9.330 |
|         invalid type |         0.287 |       1.000 |      4.641 |    5.858 |     15.125 |          4.428 |  280.253 |      52.497 |      6.520 |
|       invalid length |         0.241 |       1.000 |      5.387 |    8.320 |     82.664 |          4.737 |  428.483 |     128.677 |      8.140 |
|    invalid last item |         0.059 |       1.000 |      7.758 |    2.405 |     27.682 |          3.777 |  138.110 |      39.130 |     10.101 |

Every number is the time of a check divided by the time of a plain Python
function that does the same (`python func` is 1.000); less is better.
"no validation" is the cost of the scenario without any check. The scenarios
are in `performance_testing/`; `make perf` runs them and installs the
libraries they compare with. The tables come from an earlier run on one machine: run `make perf` for the
numbers of yours.
