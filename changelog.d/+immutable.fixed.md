Fixed the precedence of `~` and `|` against `&`: `(~a) & b` inverts `a` alone and `(a | b) & c` checks `c` after either alternative.
