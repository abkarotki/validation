Changed the format of validation errors: `args` no longer hold validators and values but a single `Violation`; `ValidationError` is still a `ValueError` (pre-alpha, breaking).
Changed the cost of violations: in the fast mode they cost about 1.3 to 1.6 times more to create on invalid data in the performance comparison; valid data is unchanged.
