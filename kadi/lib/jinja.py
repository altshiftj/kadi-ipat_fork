from flask import render_template
from jinja2 import nodes
from jinja2.ext import Extension


class SnippetExtension(Extension):
    tags = set(['snippet'])

    def parse(self, parser):
        kwargs = []

        # Token that started the tag.
        tag = next(parser.stream)

        # Parse the snippet name.
        name = parser.parse_expression()

        if parser.stream.skip_if('comma'):
            # Parse the key/value-arguments.
            while parser.stream.current.type != 'block_end':
                if kwargs:
                    parser.stream.expect('comma')

                key = next(parser.stream)
                key = nodes.Const(key.value, lineno=key.lineno)

                parser.stream.expect('assign')

                value = parser.parse_expression()
                kwargs.append(nodes.Pair(key, value, lineno=key.lineno))

        return nodes.CallBlock(
                self.call_method('_render_snippet',
                                 [name, nodes.Dict(kwargs)]), [], [], []
            ).set_lineno(tag.lineno)

    def _render_snippet(self, name, kwargs, caller):
        return render_snippet(name, **kwargs)


def render_snippet(snippet, _module=None, **kwargs):
    module = _module + '/' if _module else ''
    return render_template(
        ['{}snippets/{}.html'.format(module, snippet)],
        **kwargs,
    )


def pluralize(number, singular='', plural='s'):
    return singular if number == 1 else plural


def durationformat(seconds):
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
