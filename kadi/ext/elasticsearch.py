from elasticsearch import Elasticsearch as _Elasticsearch
from flask import _app_ctx_stack, current_app

class Elasticsearch():
    def __init__(self, app=None):
        self.app = app
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        app.config.setdefault('ELASTICSEARCH_HOSTS', 'http://localhost:9200')

    def __getattr__(self, attr):
        ctx = _app_ctx_stack.top
        if ctx is not None:
            if not hasattr(ctx, 'elasticsearch'):
                hosts = current_app.config.get('ELASTICSEARCH_HOSTS')
                if isinstance(hosts, str):
                    hosts = [hosts]
                ctx.elasticsearch = _Elasticsearch(hosts=hosts)
            return getattr(ctx.elasticsearch, attr)

es = Elasticsearch()
