def pluralize(number, singular='', plural='s'):
    """Return a substring to pluralize another string based on a number.

    :param number: The number to check for pluralization.
    :param singular: (optional) The value to append in the 'singular' case.
    :param plural: (optional) The value to append in the 'plural' case.
    :return: The substring to append.
    """
    return singular if number == 1 else plural


def durationformat(seconds):
    """Format a pretty duration string based on an amount of seconds.

    **Example:**

    .. code-block:: python3

        >>> durationformat(12345)
        '3 hours, 25 minutes, 45 seconds'

    :param seconds: The amount of seconds.
    :return: The formatted string.
    """
    if seconds <= 0:
        return '0 seconds'

    units = [
        ('second', 60),
        ('minute', 60),
        ('hour', 24),
        ('day', 7),
        ('week', None),
    ]

    result = ''
    current_value = new_value = seconds

    for unit, factor in units:
        if factor is not None:
            new_value = current_value // factor
            current_value = current_value % factor

        if current_value > 0:
            plural = ''
            if current_value > 1:
                plural = 's'

            result = '{value} {unit}{plural}{rest}'.format(
                value=current_value,
                unit=unit,
                plural=plural,
                rest=', ' + result if result else '',
            )

        current_value = new_value

    return result
