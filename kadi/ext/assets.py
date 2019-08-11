from functools import partial

from flask_assets import Bundle, Environment
from webassets.filter import register_filter
from webassets.filter.cssrewrite import CSSRewrite

# https://github.com/miracle2k/webassets/issues/508
class _CSSRewrite(CSSRewrite):
    name = '_cssrewrite'

    def rewrite_url(self, m):
        url = m.groups()[1]
        if (url.startswith('data:') or url.startswith('"data:')
                or url.startswith("'data:")):
            return m.group(0)
        else:
            return super().rewrite_url(m)

register_filter(_CSSRewrite)

css_app = Bundle(
    'css/kadi.css',
    filters=['_cssrewrite', 'cssmin'],
    output='dist/bundles/app.css',
)

css_vendor = Bundle(
    'bootstrap/dist/css/bootstrap.min.css',
    'bootstrap-datepicker/dist/css/bootstrap-datepicker3.min.css',
    'vendor/bootswatch/flatly.min.css', # Custom version without Google fonts.
    'dropzone/dist/min/dropzone.min.css',
    '@fortawesome/fontawesome-free/css/all.min.css',
    'select2/dist/css/select2.min.css',
    '@ttskch/select2-bootstrap4-theme/dist/select2-bootstrap4.min.css',
    filters='_cssrewrite',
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
    'vue/dist/vue.js',
    output='dist/bundles/vendor.js',
)

def register_bundles(app, assets):
    with app.app_context():
        assets.load_path = app.config['ASSETS_LOAD_PATH']

    assets.register('css_app', css_app)
    assets.register('css_vendor', css_vendor)

    if app.debug:
        assets.register('js_app', js_app())
        assets.register('js_vendor', js_vendor())
    else:
        assets.register('js_app', js_app(filters='uglifyjs'))
        assets.register('js_vendor', js_vendor(filters='uglifyjs'))

assets = Environment()
