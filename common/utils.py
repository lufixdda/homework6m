from django.core.cache import cache

CONFIRMATION_CODE_TTL = 5 * 60  # 5 minutes


def confirmation_code_key(user_id):
    return f"confirmation_code_{user_id}"


def set_confirmation_code(user_id, code):
    cache.set(confirmation_code_key(user_id), code, timeout=CONFIRMATION_CODE_TTL)


def get_confirmation_code(user_id):
    return cache.get(confirmation_code_key(user_id))


def delete_confirmation_code(user_id):
    cache.delete(confirmation_code_key(user_id))
