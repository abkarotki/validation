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
errors somebody looks at, by a report builder, a visitor that walks the error. The cost of a report
is paid by the one who asks for it, and the format is not tied to the checks.

## Why validators are immutable

A validator never changes after it is built. `&`, `|` and `~` build a node
over their operands: `AllOfValidator` (all members pass, in order),
`AnyOfValidator` (the first passing member wins; if none passes, one
`ANY_OF` error holds the error of each) and `NotValidator` (the member's
failure is the success). A leaf, such as `TypesValidator`, checks one thing.
`a & b & c` is one node of three members, not a chain of nodes of two.

Nodes hold their operands, they do not copy them. The operand `a` of
`a & b` and of `a | c` is the same object in both trees, and it stays as it
was. Combining used to copy the whole left tree (by pickling it), which cost
hundreds of microseconds and tens of kilobytes of temporary memory for a
small tree, and every use of a preset copied it again. Now an operator makes
one small object that points at the operands, so a validator can be shared
by any number of trees; `named()` makes a shallow copy of one node and
shares its members.

Without mutation there is no need for `conjoin`, `disjoin`, `invert`,
`set_final`, `clone` and `&=`: `v &= x` rebinds `v` to a new validator.
Presets cannot be damaged by a user, so there is nothing to mark final.

The shape of the tree also fixes the precedence. A validator that carried its
conjunctions and disjunctions itself turned `(~str) & (>=0)` into the
inversion of the whole `str & (>=0)`, and `(int | str) & (>=0)` into
`(int & (>=0)) | str`. A node keeps what the parentheses group:
`(~str) & (>=0)` inverts `str` alone, and `(int | str) & (>=0)` checks the
range after either type.

A long chain built as `v = v & x` in a loop makes a new node on each step
and spreads the previous one into it, which is a copy of its members every
time. Give the chain at once instead: `AllOfValidator(*items)` makes one
node.

The immutability is by the API only: the state is private and nothing
changes it. The classes use no `__slots__`, frozen dataclass or
`__setattr__` guard: a guard would add work to every construction and
`named()`, and it would still not stop someone who is set on changing a
private attribute. A pickle of a validator of 0.5.x does not load, as the
structure differs; a pickle of a new one does.

## What a combination costs

Building a combination is cheap: an operator makes one small node, about
a microsecond on the host the library is developed on (approximate: measured
with `timeit`, a two-member `&` took about 0.6 microseconds and `named()`
about 3). Calling it is a chain of calls, and every link costs. `a & b & c`
can be several times slower than one validator that checks the same
directly. Measure a combination before you rely on it, and order its parts by
cost. See [performance](performance.md) for the comparison with other
libraries.

## Why a contract builds a validator of a dict

`from_dataclass` returns a validator of the raw dict, not of an instance. The
data comes as a dict (parsed JSON, a form) and must be checked before an
object is built: the constructor of a dataclass checks nothing, and an
object made of wrong data is already a wrong object. Validation passes or
raises; filling the object is another job with its own builders.

## What the type parameter means

`BaseValidator[str]` says what the validator can be called with: its input,
not a result, as a validator only passes or raises. The aim is to catch a
value of a type known from the code: `StringRegexValidator(r"a")(5)` is an
error of the type checker. A raw value of unknown type is `Any`, and the
checker lets it into any validator.

The parameter is contravariant: if a validator accepts `Any` or `Sized`,
it also accepts a `str`, so it fits where a `BaseValidator[str]` is
expected. This is why a type check such as `str_type_validator` (it takes
`Any`) can stand anywhere in a chain of `str` validators.

A combination takes the type both parts accept. A type check on the left
lets `Any` through: `str_type_validator & SizeValidator(1)` is a validator
of `Any`, as the check itself rejects a foreign type. Without it,
`SizeValidator(1) & StringRegexValidator(r"a")` is a validator of `str`,
and `StringRegexValidator(r"a") & str_type_validator` too: the regex goes
first and would raise `TypeError` on an `int`.

A plain function takes its own input type: `SizeValidator(1) & is_titled`
with `def is_titled(value: str)` is a validator of `str` (a `str` is
`Sized`, so the type both accept is `str`). This works for the validators of
`Sized` (`SizeValidator`, `SizeRangeValidator`); a validator of another type
and a function of a different type (`StringRegexValidator(...) & is_positive`
with `value: int`) is an error of the checker. A function on the left gives
`Any`, as a type check does, but it is not one: `(is_titled &
str_type_validator)(5)` passes the type checker and raises `AttributeError`
at run time, because the function runs first and knows nothing of `int`.
Put the type check first.

The n-ary constructor is stricter than the operator:
`AllOfValidator(str_type_validator, StringRegexValidator(r"a"))` is a
validator of `str`, where the operator form with the check on the left is
`Any`. The stricter type is safe, only less convenient for a raw value.
