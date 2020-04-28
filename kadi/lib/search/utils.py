# Copyright 2020 Karlsruhe Institute of Technology
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.


from elasticsearch.exceptions import NotFoundError, RequestError
from elasticsearch_dsl import Search
from flask import current_app

from kadi.lib.format import timestamp

from .elasticsearch import es


def create_index(model, force=False):
    """Create a new search index if it does not exist yet.

    The name of the index will be in the form of ``'<tablename>_<timestamp>'``,
    where ``<tablename>`` depends on the given model. An alias ``<tablename>``
    pointing to the actual index will also be created automatically if it does
    not exist yet.

    :param model: The model to create the index of. See also
        :class:`.SearchableMixin`.
    :param force: (optional) Flag indicating wether a new index should be
        created even if one already exists. Note that if an alias already
        exists it will not be updated automatically to point to the new index.
    :return: The name of the newly created index or ``None`` if no new index
        was or could be created.
    """
    alias = model.__tablename__
    alias_exists = es.indices.exists(alias)

    if not alias_exists or force:
        index = '{}_{}'.format(alias, timestamp(include_micro=True))
        mapping_class = model.get_mapping_class()

        try:
            mapping_class.init(using=es, index=index)

            if not alias_exists:
                es.indices.put_alias(index=index, name=alias)

            return index

        except RequestError as e:
            current_app.logger.exception(e)

    return None


def add_to_index(obj, index=None):
    """Add an object to its corresponding search index.

    :param obj: The object to index. See also :class:`.SearchableMixin`.
    :param index: (optional): The name of an index that should be used instead
        of the alias corresponding to the given object. See also
        :func:`create_index`.
    :return: ``True`` if the object was indexed successfully, ``False``
        otherwise.
    """
    index = index if index is not None else obj.__tablename__
    mapping_class = obj.get_mapping_class()

    document = mapping_class()
    document.meta.id = obj.id

    for attr in mapping_class.get_attributes():
        if hasattr(obj, attr):
            setattr(document, attr, getattr(obj, attr))

    try:
        document.save(using=es, index=index)
    except RequestError as e:
        current_app.logger.exception(e)
        return False

    return True


def remove_from_index(obj, index=None):
    """Remove an object from its corresponding search index.

    :param obj: The object to remove from the index. See also
        :class:`.SearchableMixin`.
    :param index: (optional): The name of an index that should be used instead
        of the alias corresponding to the given object. See also
        :func:`create_index`.
    :return: ``True`` if the object was removed successfully, ``False``
        otherwise.
    """
    index = index if index is not None else obj.__tablename__
    mapping_class = obj.get_mapping_class()

    try:
        document = mapping_class.get(using=es, index=index, id=obj.id)
        document.delete(using=es)
    except NotFoundError:
        pass
    except RequestError as e:
        current_app.logger.exception(e)
        return False

    return True


def search_index(index, query, start=0, end=10, sort='_score', filter_ids=None,
                 highlight_fields=None, highlight_options=None):
    """Query a specific search index.

    :param index: The name of the search index.
    :param query: The search query.
    :param start: (optional) The start index of the results to return.
    :param end: (optional) The end index of the results to return.
    :param sort: (optional) The name of a field or a list of multiple fields to
        sort on.
    :param filter_ids: (optional) A list of IDs to restrict the search results
        to.
    :param highlight_fields: (optional) A list of fields to highlight. No
        fields will be highlighted if not specified.
    :param highlight_options: (optional) A dictionary containing options used
        for highlighting.
    :return: A response object as returned by the Elasticsearch DSL or ``None``
        if the request returned an error.
    """
    search = Search(using=es, index=index)
    search = search.extra(track_total_hits=True)

    if query:
        search = search.query(
            'multi_match',
            query=query,
            fields=['*'],
            fuzziness='AUTO',
        )

    if filter_ids is not None:
        search = search.filter('ids', values=filter_ids)

    if highlight_fields:
        for field in highlight_fields:
            search = search.highlight(field)

        if highlight_options:
            search = search.highlight_options(**highlight_options)

    if not isinstance(sort, list):
        sort = [sort]

    search = search.sort(*sort)
    search = search[start:end]

    try:
        response = search.execute()
    except RequestError as e:
        current_app.logger.exception(e)
        return None

    return response
