# Rules of validation for the coder

Besides the rules of the Python libraries of the kit, below:

- A public class is in the `__all__` of its module and in the import and
  the `__all__` of `validation/__init__.py`.
- Docs of a change: a fragment in `changelog.d/` (an empty
  `+<slug>.misc.md` for an internal change), the README for consumers
  when the API changes.
- Targets: `make format`, then `make check`. Coverage stays at or
  above 95%.

Rules of the kit for Python libraries:

- Class members, top to bottom: class attributes and slots; static methods;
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
- Type parameters are named after what fills them (`ResultType`,
  `EntityType`, `**ConstructorParams`), never `T`, `T1`, `R`, `V`, `P`.
