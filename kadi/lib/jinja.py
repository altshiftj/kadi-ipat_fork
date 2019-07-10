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
            # Parse the arguments.
            while parser.stream.current.type != 'block_end':
                if kwargs:
                    parser.stream.expect('comma')

                key = next(parser.stream)
                key = nodes.Const(key.value, lineno=key.lineno)

                parser.stream.expect('assign')

                value = parser.parse_expression()
                kwargs.append(nodes.Pair(key, value, lineno=key.lineno))

        return nodes.CallBlock(
            self.call_method(
                '_render_snippet', [name, nodes.Dict(kwargs)]), [], [], []) \
                .set_lineno(tag.lineno)

    def _render_snippet(self, name, kwargs, caller):
        return render_snippet(name, **kwargs)

def render_snippet(snippet, _module=None, **kwargs):
    module = _module + '/' if _module else ''
    return render_template(
        ['{}snippets/{}.html'.format(module, snippet), 'snippets/default.html'],
        **kwargs,
    )

def pluralize(number, singular='', plural='s'):
    if number == 1:
        return singular
    else:
        return plural
