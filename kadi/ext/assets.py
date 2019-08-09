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
    output='dist/bundles/app.min.css',
)

css_vendor = Bundle(
    'vendor/bootstrap/css/bootstrap.min.css',
    'vendor/bootstrap-datepicker/css/bootstrap-datepicker3.min.css',
    'vendor/bootswatch/flatly.min.css',
    'vendor/dropzone/min/dropzone.min.css',
    'vendor/font-awesome/css/all.min.css',
    'vendor/select2/css/select2.min.css',
    'vendor/select2/bootstrap4/select2-bootstrap4.min.css',
    filters='_cssrewrite',
    output='dist/bundles/vendor.min.css',
)

js_app = Bundle(
    'js/kadi.js',
    'js/components/*.js',
    'js/components/*/*.js',
    'js/plugins/*.js',
    filters='closure_js',
    output='dist/bundles/app.min.js',
)

js_app_debug = Bundle(
    'js/kadi.js',
    'js/components/*.js',
    'js/components/*/*.js',
    'js/plugins/*.js',
    output='dist/bundles/app.js',
)

js_vendor = Bundle(
    'vendor/jquery/jquery-3.4.1.min.js',
    'vendor/popper/popper.min.js',
    'vendor/bootstrap/js/bootstrap.min.js',
    'vendor/bootstrap-datepicker/js/bootstrap-datepicker.min.js',
    'vendor/moment/moment.min.js',
    'vendor/dropzone/min/dropzone.min.js',
    'vendor/select2/js/select2.min.js',
    'vendor/sortable/Sortable.min.js',
    'vendor/markdown-it/markdown-it.min.js',
    'vendor/markdown-it/plugins/footnote/markdown-it-footnote.min.js',
    'vendor/markdown-it/plugins/sub/markdown-it-sub.min.js',
    'vendor/markdown-it/plugins/sup/markdown-it-sup.min.js',
    'vendor/vue/vue.min.js',
    output='dist/bundles/vendor.min.js',
)

js_vendor_debug = Bundle(
    'vendor/jquery/jquery-3.4.1.js',
    'vendor/popper/popper.js',
    'vendor/bootstrap/js/bootstrap.js',
    'vendor/bootstrap-datepicker/js/bootstrap-datepicker.js',
    'vendor/moment/moment.js',
    'vendor/dropzone/dropzone.js',
    'vendor/select2/js/select2.js',
    'vendor/sortable/Sortable.js',
    'vendor/markdown-it/markdown-it.js',
    'vendor/markdown-it/plugins/footnote/markdown-it-footnote.js',
    'vendor/markdown-it/plugins/sub/markdown-it-sub.js',
    'vendor/markdown-it/plugins/sup/markdown-it-sup.js',
    'vendor/vue/vue.js',
    output='dist/bundles/vendor.js',
)

def register_bundles(app, assets):
    assets.register('css_app', css_app)
    assets.register('css_vendor', css_vendor)

    if app.debug:
        assets.register('js_app', js_app_debug)
        assets.register('js_vendor', js_vendor_debug)
    else:
        assets.register('js_app', js_app)
        assets.register('js_vendor', js_vendor)

assets = Environment()
