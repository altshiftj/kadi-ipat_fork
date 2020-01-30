from flask import current_app
from jinja2 import Markup

from kadi.lib.utils import flatten_list


def run_hook(name, _flatten_results=True, **kwargs):
    r"""Run the plugin hook with the given name.

    :param name: The name of the hook.
    :param _flatten_results: (optional) A bool indicating if the results of
        each plugin should be flattened into a single, non-nested list.
    :param \**kwargs: Additional keyword arguments that will be passed to the
        hook.
    :return: The results of all hooks as a list or an empty list if the given
        hook was not found.
    """
    try:
        hook = getattr(current_app.plugin_manager.hook, name)
        results = hook(**kwargs)

        if _flatten_results:
            results = flatten_list(results)

    except AttributeError:
        results = []

    return results


def template_hook(name, **kwargs):
    r"""Run the plugin hook with the given name inside a template.

    Uses :func:`run_hook` and also joins all results together as a string ready
    to be inserted into a template.

    :param name: The name of the hook.
    :\**kwargs: Additional keyword arguments that will be passed to the
        hook.
    :return: The template string or an empty string if the given hook was not
        found.
    """
    results = run_hook(name, **kwargs)
    return Markup('\n'.join(results))
