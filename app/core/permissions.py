from sqladmin.authorization import Action


ROLE_PERMISSIONS: dict[str, set[str]] = {
    'user': set(),
    'manager': {
        'product:read',
        'product:create',
        'product:update',
        'category:read',
        'user:read',
        # 'category:create',
        # 'category:update',
    },
    'admin': {'*'},
    'superadmin': {'*'},
    'god': {'*'},
}


SQL_ADMIN_ACTION_MAP: dict[str, str] = {
    Action.LIST: 'read',
    Action.DETAILS: 'read',
    Action.CREATE: 'create',
    Action.EDIT: 'update',
    Action.DELETE: 'delete',
    Action.EXPORT: 'read',
}

ROLE_LEVEL: dict[str, int] = {
    'user': 0,
    'manager': 10,
    'admin': 20,
    'superadmin': 100,
    'god': 1000000000000000000,
}

DEFAULT_ROLE = 'user'

def normalize_role(role: str | None) -> str:
    if not role or role not in ROLE_LEVEL:
        return DEFAULT_ROLE
    return role



def is_staff_role(role: str) -> bool:
    return bool(ROLE_PERMISSIONS.get(role))

def has_permission(role: str, permission: str) -> bool:
    perms = ROLE_PERMISSIONS.get(role, set())
    return '*' in perms or permission in perms

def has_sqladmin_permission(role: str, identity: str, action: str) -> bool:
    if action.startswith('action:'):
        custom_action = action.removeprefix('action:')
        if custom_action == 'block-users':
            return has_permission(role, f'{identity}:block')
        if custom_action == 'unblock-users':
            return has_permission(role, f'{identity}:unblock')

    mapped = SQL_ADMIN_ACTION_MAP.get(action)
    if mapped is None:
        return False
    return has_permission(role, f'{identity}:{mapped}')





def can_manage_target_role(actor_role: str, target_role: str) -> bool:
    # if not has_permission(actor_role, 'user:block'):
    #     return False
    #
    # if actor_role == 'superadmin':
    #     return target_role != 'superadmin'


    if actor_role not in ROLE_LEVEL or target_role not in ROLE_LEVEL:
    # if actor_role not in ROLE_LEVEL:
        return False

    return ROLE_LEVEL.get(actor_role, 0) > ROLE_LEVEL.get(target_role, 0)





# def can_assign_role(actor_role: str, new_role: str) -> bool:
#     if actor_role not in ROLE_LEVEL or new_role not in ROLE_LEVEL:
#         return False
#     return ROLE_LEVEL.get(new_role, 0) < ROLE_LEVEL.get(actor_role, 0)