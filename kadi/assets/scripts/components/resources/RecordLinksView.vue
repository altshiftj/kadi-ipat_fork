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
  <paginated-data :endpoint="endpoint" :placeholder="placeholder" :per-page="perPage" ref="pagination">
    <template v-slot="props">
      <p>
        <strong>{{ title }}</strong>
        <span class="badge badge-pill badge-light text-muted">{{ props.total }}</span>
      </p>

      <div class="card-columns">
        <div v-for="recordLink in props.items">
          <a :href="direction === 'to' ? recordLink.record_to._links.view : recordLink.record_from._links.view">
            <div class="card mb-3">
              <div class="card-header py-1">{{ recordLink.name }}</div>
              <div class="card-body py-2">
                <basic-resource-info :resource="direction === 'to' ? recordLink.record_to : recordLink.record_from"
                                     :description="true">
                </basic-resource-info>
              </div>
              <div class="card-footer py-1">
                <small class="text-muted">
                  Created at
                  <local-timestamp :timestamp="recordLink.created_at"></local-timestamp>
                </small>
              </div>
            </div>
          </a>
        </div>
      </div>
    </template>
  </paginated-data>
</template>

<script>
export default {
  props: {
    title: String,
    endpoint: String,
    placeholder: {
      type: String,
      default: "No records.",
    },
    perPage: {
      type: Number,
      default: 6
    },
    direction: {
      type: String,
      default: "to"
    }
  }
};
</script>
