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
    output='dist/app.min.css',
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
    output='dist/vendor.min.css',
)

js_app = Bundle(
    'js/kadi.js',
    'js/components/*.js',
    'js/plugins/*.js',
    filters='closure_js',
    output='dist/app.min.js',
)

js_vendor = Bundle(
    'vendor/jquery/jquery-3.4.1.min.js',
    'vendor/popper/popper.min.js',
    'vendor/bootstrap/js/bootstrap.min.js',
    'vendor/are-you-sure/are-you-sure.min.js',
    'vendor/bootstrap-datepicker/js/bootstrap-datepicker.min.js',
    'vendor/moment/moment.min.js',
    'vendor/dropzone/min/dropzone.min.js',
    'vendor/select2/js/select2.min.js',
    'vendor/vue/vue.min.js',
    output='dist/vendor.min.js',
)

assets = Environment()
assets.register('css_app', css_app)
assets.register('css_vendor', css_vendor)
assets.register('js_app', js_app)
assets.register('js_vendor', js_vendor)
