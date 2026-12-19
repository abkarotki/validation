# Explanation

## Why a check stops at the first failure

A validator runs its checks in order and raises on the first failure. This is
the cheapest way to say "invalid", and it protects the checks that follow: in
`TypesValidator(str) & StringRegexValidator(...)` the regex never sees a
number. A report with all the failures would have to decide which checks
still make sense after a failure; that is a design of its own and it is not
done yet.

## Why the error is a plain `ValueError`

The library is meant to be fast on valid and on rejected data alike. An error
that builds a message, a path and a typed object at every failure costs
several times the check itself, and most rejected values never get read.

So a failed check raises a `ValueError` of one shape (`code`, `owner`,
`value`, `details`) and nothing else. A report is built later, only for the
errors somebody looks at, by `explain` and a visitor. The cost of a report
is paid by the one who asks for it, and the format is not tied to the checks.

## How a validator is built

A validator holds a chain of conjoined checks (its own and the ones added by
`&`) and a list of disjoined chains (added by `|`):

```python
[
    [<own check>, *<conjoined validators>],
    *<disjoined validators>,
]
```

It runs the first chain. If it passes, the disjoined validators are not
touched. If it fails and there are disjoined validators, they run in order
until one passes; if none does, the error is `ANY_OF` with the failure of the
chain and the failure of each alternative. `~` flips the validator: a value
that passes is the failure.

## Immutable presets, mutable validators

`&`, `|` and `~` copy the validator before they change it, so the operands
stay as they were. The methods `conjoin`, `disjoin` and `invert` and the
operators `&=` and `|=` change the validator itself; if it is used in other
places, copy it first with `clone()`. The validators of `validation.presets`
are shared by every user of the library and are final: a change raises
`RuntimeError`.

`clone()` pickles the validator, so everything a validator holds must be
picklable.

## What a combination costs

A combination is a chain of calls, and every link costs. `a & b & c` can be
several times slower than one validator that checks the same directly.
Measure a combination before you rely on it, and order its parts by cost.
See [performance](performance.md) for the comparison with other libraries.
