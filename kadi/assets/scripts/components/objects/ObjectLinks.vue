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
      <span class="badge badge-pill badge-light text-muted">{{ objects.length }}</span>
    </p>

    <ul class="list-group mb-3" v-if="objects.length > 0">
      <li class="list-group-item py-1" v-for="object in paginatedObjects">
        <div class="d-sm-flex justify-content-between align-items-center">
          <div>
            <a :href="object._links.view">
              <small>
                <i class="fa mr-1"
                   :class="{'fa-lock': object.visibility === 'private',
                            'fa-lock-open': object.visibility === 'public'}">
                </i>
              </small>
              <strong>{{ object.title }}</strong>
              <br>
              <small>@{{ object.identifier }}</small>
            </a>
          </div>

          <button type="button" class="btn btn-sm btn-light" @click="removeLink(object)">
            <i class="fa fa-trash"></i>
          </button>
        </div>
      </li>
    </ul>

    <em class="text-muted" v-if="objects.length === 0 && initialized">{{ placeholder }}</em>
    <i class="fa fa-circle-notch fa-spin" v-if="!initialized"></i>

    <list-control :list="objects"
                  :total="filteredObjects.length"
                  :filter-props="['title', 'identifier']"
                  @update-page="page = $event"
                  @filter-items="filteredObjects = $event">
    </list-control>
  </div>
</template>

<script>
export default {
  data: function() {
    return {
      objects: [],
      filteredObjects: [],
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
    removeLink: function(object) {
      if (!confirm(`Are you sure you want to remove '${object.title}'?`)) {
        return;
      }

      $.ajax({
        url: object._actions.remove_link,
        method: 'DELETE'
      }).done(() => {
        kadi.utils.removeFromList(this.objects, object);
      }).fail(xhr => kadi.alert('Error removing link.', {xhr}));
    }
  },
  computed: {
    paginatedObjects: function() {
      return kadi.utils.paginateList(this.filteredObjects, this.page, this.perPage);
    }
  },
  mounted: function() {
    $.ajax(this.endpoint).done(data => {
      this.objects = data;
      this.initialized = true;
    }).fail(xhr => kadi.alert('Error loading objects.', {xhr}));
  }
};
</script>
