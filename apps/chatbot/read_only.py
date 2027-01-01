"""Make it impossible for the chatbot to change the database."""
from contextlib import contextmanager

from django.db import connection


class WriteBlocked(Exception):
    pass


def _only_select(execute, sql, params, many, context):
    if not sql.lstrip().upper().startswith('SELECT'):
        raise WriteBlocked('The chatbot may only read from the database.')
    return execute(sql, params, many, context)


@contextmanager
def read_only():
    """Inside this block every query except SELECT raises WriteBlocked."""
    with connection.execute_wrapper(_only_select):
        yield
