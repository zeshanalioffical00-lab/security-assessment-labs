"""Model report access in a fictional multi-tenant API. No HTTP calls."""
from dataclasses import dataclass
from itertools import product
import json


@dataclass(frozen=True)
class User:
    tenant: str
    name: str
    role: str
    active: bool = True


@dataclass(frozen=True)
class Report:
    tenant: str
    owner: str
    locked: bool = False


def allowed(user, report, action):
    if not user.active or not user.name or not user.tenant:
        return False
    if user.tenant != report.tenant or user.role not in ('author', 'reviewer'):
        return False
    owns = user.name == report.owner
    if action == 'read':
        return owns or user.role == 'reviewer'
    if report.locked:
        return False
    if action == 'edit':
        return owns and user.role == 'author'
    if action == 'approve':
        return not owns and user.role == 'reviewer'
    return False


def matrix():
    for role, tenant, name, active, locked, action in product(
            ['author', 'reviewer', 'guest'], ['red', 'blue'], ['Jo', 'Lee'],
            [True, False], [True, False], ['read', 'edit', 'approve', 'delete']):
        user = User(tenant, name, role, active)
        yield dict(role=role, tenant=tenant, actor=name, active=active,
                   locked=locked, action=action,
                   allowed=allowed(user, Report('red', 'Jo', locked), action))


if __name__ == '__main__':
    print(json.dumps(list(matrix()), indent=2))
