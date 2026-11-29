"""Jevon: a small typed-decision model with a recurrent spatial planner.

Copyright (C) 2026 Lewis

This program is free software: you can redistribute it and/or modify it under
the terms of the GNU Affero General Public License as published by the Free
Software Foundation, either version 3 of the License, or (at your option) any
later version.

It is distributed in the hope that it will be useful, but WITHOUT ANY
WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR
A PARTICULAR PURPOSE. See the GNU Affero General Public License for more
details, in LICENSE or at <https://www.gnu.org/licenses/>.

A commercial licence without the copyleft terms is available; see
COMMERCIAL-LICENSE.md.
"""

__version__ = "0.1.0"


def __getattr__(name):                          # PEP 562
    """Expose `from_pretrained` without making `import jevon` import torch.

    The Hub helper is the first thing a reader of the model card reaches for,
    so it should be `from jevon import from_pretrained`. Importing `.hub`
    eagerly here would pull torch into every `import jevon`, including the
    ones that only want `__version__`.
    """
    if name in ("from_pretrained", "REPO_ID", "CHECKPOINT", "DEFAULT_WEIGHTS"):
        from . import hub
        return getattr(hub, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
