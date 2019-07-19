from kadi.ext.elasticsearch import es
from kadi.lib.util import rgetattr

def add_to_index(index, obj):
    body = {}
    for attr in rgetattr(obj, 'Meta.searchable', []):
        body[attr] = getattr(obj, attr, '')
    es.index(index=index, id=obj.id, body=body)

def remove_from_index(index, obj):
    es.delete(index=index, id=obj.id)

def search_index(index, query, page=1, per_page=10, filter_ids=[]):
    body = {
        'query': {
            'bool': {
                'must': {'multi_match': {'query': query, 'fields': ['*']}},
                'filter': {'ids': {'values': filter_ids}},
            },
        },
        'from': (page - 1) * per_page,
        'size': per_page,
    }

    results = es.search(index=index, body=body)

    hits = [int(hit['_id']) for hit in results['hits']['hits']]
    total = results['hits']['total']['value']

    return hits, total
