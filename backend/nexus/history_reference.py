"""Explicit indexed ID lookup; deliberately separate from broad history text search."""
from dataclasses import dataclass
import re

from .security import fail


@dataclass(frozen=True)
class Reference:
    kind: str
    identifier: str
    prefix: bool

    @property
    def binding(self):
        return f'{self.kind}:{"prefix" if self.prefix else "exact"}:{self.identifier}'

    def condition(self, column):
        if not self.prefix:
            return column == self.identifier
        # Generated UUIDs use lowercase hex. Explicit bounds let the ordinary
        # ID B-tree narrow candidates; the literal prefix predicate remains.
        upper = f'{int(self.identifier, 16) + 1:08x}' if self.identifier != 'ffffffff' else 'g'
        return (column >= self.identifier) & (column < upper) & column.startswith(self.identifier, autoescape=True)


def parse_reference(value, default_kind):
    value = value.strip()
    if not value:
        return None
    kind = default_kind
    typed = value[:4].upper() in ('ACT-', 'APR-')
    if typed:
        kind = 'action' if value[:4].upper() == 'ACT-' else 'approval'
        value = value[4:]
    if default_kind == 'action' and kind != 'action':
        fail(422, 'INVALID_REFERENCE', 'Use an ACT reference in action history.')
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._:-]{0,99}', value):
        fail(422, 'INVALID_REFERENCE', 'Enter a full request ID or the ACT/APR reference shown on a record.')
    if typed and re.fullmatch(r'[a-fA-F0-9]{8}', value):
        return Reference(kind, value.lower(), True)
    if re.fullmatch(r'[a-fA-F0-9]{8}(?:-[a-fA-F0-9]{4}){3}-[a-fA-F0-9]{12}', value):
        value = value.lower()
    return Reference(kind, value, False)
