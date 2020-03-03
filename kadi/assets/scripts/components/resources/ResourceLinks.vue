<!-- Copyright 2020 Karlsruhe Institute of Technology
   -
   - Licensed under the Apache License, Version 2.0 (the "License");
   - you may not use this file except in compliance with the License.
   - You may obtain a copy of the License at
   -
   -     http://www.apache.org/licenses/LICENSE-2.0
   -
   - Unless required by applicable law or agreed to in writing, software
   - distributed under the License is distributed on an "AS IS" BASIS,
   - WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
   - See the License for the specific language governing permissions and
   - limitations under the License. -->

<template>
  <div>
    <p>
      <strong>{{ title }}</strong>
      <span class="badge badge-pill badge-light text-muted">{{ resources.length }}</span>
    </p>

    <ul class="list-group mb-3" v-if="resources.length > 0">
      <li class="list-group-item py-1" v-for="resource in paginatedResources">
        <div class="d-sm-flex justify-content-between align-items-center">
          <div>
            <a :href="resource._links.view">
              <small>
                <i class="fa mr-1"
                   :class="{'fa-lock': resource.visibility === 'private',
                            'fa-lock-open': resource.visibility === 'public'}">
                </i>
              </small>
              <strong>{{ resource.title }}</strong>
              <br>
              <small>@{{ resource.identifier }}</small>
            </a>
          </div>

          <button type="button" class="btn btn-sm btn-light" @click="removeLink(resource)">
            <i class="fa fa-trash"></i>
          </button>
        </div>
      </li>
    </ul>

    <em class="text-muted" v-if="resources.length === 0 && initialized">{{ placeholder }}</em>
    <i class="fa fa-circle-notch fa-spin" v-if="!initialized"></i>

    <list-control :list="resources"
                  :total="filteredResources.length"
                  :filter-props="['title', 'identifier']"
                  @update-page="page = $event"
                  @filter-items="filteredResources = $event">
    </list-control>
  </div>
</template>

<script>
export default {
  data: function() {
    return {
      resources: [],
      filteredResources: [],
      page: 1,
      initialized: false
    }
  },
  props: {
    title: String,
    placeholder: String,
    endpoint: String,
    perPage: {
      type: Number,
      default: 10
    }
  },
  methods: {
    removeLink: function(resource) {
      if (!confirm(`Are you sure you want to remove '${resource.title}'?`)) {
        return;
      }

      $.ajax({
        url: resource._actions.remove_link,
        method: 'DELETE'
      }).done(() => {
        kadi.utils.removeFromList(this.resources, resource);
      }).fail(xhr => kadi.alert('Error removing link.', {xhr}));
    }
  },
  computed: {
    paginatedResources: function() {
      return kadi.utils.paginateList(this.filteredResources, this.page, this.perPage);
    }
  },
  mounted: function() {
    $.ajax(this.endpoint).done(data => {
      this.resources = data;
      this.initialized = true;
    }).fail(xhr => kadi.alert('Error loading resources.', {xhr}));
  }
};
</script>
