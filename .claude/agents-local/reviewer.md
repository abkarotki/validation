# Rules of validation for the reviewer

Besides the rules of the Python libraries of the kit, below:

- Rules of step 3: those of `.claude/agents-local/coder.md`, a missing
  changelog line, comments that tell what the code says.
- Test rules: `.claude/agents-local/tester.md`.
- Checks: `make lint`, `make coverage`.

Rules of the kit for Python libraries:

- A class of the change whose members are out of this order is a finding
  (code that was not touched is not): class attributes and slots; static methods;
  class methods (`__init_subclass__` among them, written with an explicit
  `@classmethod`); `__init__`; properties; the other special methods
  (`__repr__`, `__eq__`, `__next__`, ...); the instance methods. Within a
  group the public members come first, then the private ones; the overloads
  of one method stay together, directly above its implementation. A
  flake8 plugin (`flake8-class-attributes-order`) can keep it, but only with
  `--class-attributes-order=docstring,meta_class,nested_class,constant,field,
  outer_field,static_method,class_method,__new__,__init__,__post_init__,
  property_method,magic_method,method,private_method` (as one value, no
  spaces): its default puts the class methods below `__init__`.
