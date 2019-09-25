import os
from functools import partial

from flask_assets import Bundle, Environment
from webassets.filter import register_filter
from webassets.filter.cleancss import CleanCSS
from webassets.filter.cssrewrite import CSSRewrite
from webassets.filter.sass import Sass


# https://github.com/miracle2k/webassets/issues/508
class _CSSRewrite(CSSRewrite):
    def rewrite_url(self, m):
        url = m.groups()[1]
        if (url.startswith('data:') or url.startswith('"data:')
                or url.startswith("'data:")):
            return m.group(0)
        else:
            return super().rewrite_url(m)


class CleanCSSCLI(CleanCSS):
    def input(self, _in, out, **kw):
        args = [self.binary or 'cleancss']
        if self.extra_args:
            args.extend(self.extra_args)
        self.subprocess(args, out, _in)


class NodeSass(Sass):
    name = 'node-sass'

    def _apply_sass(self, _in, out, cd=None):
        args = [self.binary or 'node-sass']
        for path in self.load_paths or []:
            if os.path.isabs(path):
                abs_path = path
            else:
                abs_path = self.resolve_path(path)
            args.extend(['--include-path', abs_path])

        return self.subprocess(args, out, _in)


register_filter(_CSSRewrite)
register_filter(CleanCSSCLI)
register_filter(NodeSass)


css_app = Bundle(
    'css/kadi.scss',
    filters=['node-sass', 'cssrewrite', 'cleancss'],
    output='dist/bundles/app.css',
)


css_vendor = Bundle(
    'vendor/bootswatch.css', # Custom version without fonts from Google.
    'bootstrap-datepicker/dist/css/bootstrap-datepicker3.css',
    'dropzone/dist/dropzone.css',
    '@fortawesome/fontawesome-free/css/all.css',
    'select2/dist/css/select2.css',
    '@ttskch/select2-bootstrap4-theme/dist/select2-bootstrap4.css',
    filters=['cssrewrite', 'cleancss'],
    output='dist/bundles/vendor.css',
)


js_app = partial(
    Bundle,
    'js/kadi.js',
    'js/components/*.js',
    'js/components/*/*.js',
    'js/plugins/*.js',
    output='dist/bundles/app.js',
)


js_vendor = partial(
    Bundle,
    'jquery/dist/jquery.js',
    'popper.js/dist/umd/popper.js',
    'bootstrap/dist/js/bootstrap.js',
    'bootstrap-datepicker/dist/js/bootstrap-datepicker.js',
    'dropzone/dist/dropzone.js',
    'moment/moment.js',
    'markdown-it/dist/markdown-it.js',
    'markdown-it-footnote/dist/markdown-it-footnote.js',
    'markdown-it-sub/dist/markdown-it-sub.js',
    'markdown-it-sup/dist/markdown-it-sup.js',
    'select2/dist/js/select2.js',
    'sortablejs/Sortable.js',
    output='dist/bundles/vendor.js',
)


def _register_bundle(assets, name, bundle):
    # Stops Flask-Assets from complaining on server reload.
    if assets._named_bundles.get(name) is None:
        assets.register(name, bundle)


def register_bundles(app, assets):
    node_path = os.path.join(app.static_folder, 'node_modules')
    bin_path = os.path.join(node_path, '.bin')

    app.config.setdefault('ASSETS_LOAD_PATH', [app.static_folder, node_path])
    app.config.setdefault('SASS_LOAD_PATHS', [node_path])
    app.config.setdefault('UGLIFYJS_BIN', os.path.join(bin_path, 'uglifyjs'))
    app.config.setdefault('CLEANCSS_BIN', os.path.join(bin_path, 'cleancss'))
    app.config.setdefault('SASS_BIN', os.path.join(bin_path, 'node-sass'))

    _register_bundle(assets, 'css_app', css_app)
    _register_bundle(assets, 'css_vendor', css_vendor)

    # Vue is handled seperately since it has a dedicated dev version.
    if app.debug:
        _register_bundle(assets, 'js_app', js_app())
        _register_bundle(assets, 'js_vendor', js_vendor('vue/dist/vue.js'))
    else:
        _register_bundle(assets, 'js_app', js_app(filters='uglifyjs'))
        _register_bundle(assets, 'js_vendor', js_vendor(
            'vue/dist/vue.min.js',
            filters='uglifyjs',
        ))


assets = Environment()
