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
    <slot :items="items" :total="total"></slot>

    <em class="text-muted" v-if="initialized && total === 0">{{ placeholder }}</em>
    <i class="fas fa-circle-notch fa-spin" v-if="!initialized"></i>

    <div class="row align-items-end" :class="{'mt-4': total > perPage || (enableFilter && initialized)}">
      <div class="col-lg-7 mb-2 mb-lg-0" v-show="total > perPage">
        <dynamic-pagination :endpoint="endpoint_"
                            :args="{_internal: true}"
                            :total="total"
                            :per-page="perPage"
                            @update-data="updateData"
                            ref="pagination">
        </dynamic-pagination>
      </div>
      <div class="col-lg-5" v-if="enableFilter && initialized">
        <div class="input-group">
          <input class="form-control form-control-sm" type="search" :placeholder="filterPlaceholder" v-model="filter">

          <div class="input-group-append">
            <button type="button" class="btn btn-sm btn-light clear-btn" @click="filter = ''">
              <i class="fas fa-times"></i>
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  data: function() {
    return {
      items: [],
      total: 0,
      filter: '',
      endpoint_: this.endpoint,
      initialized: false
    }
  },
  props: {
    endpoint: String,
    placeholder: {
      type: String,
      default: 'No data.'
    },
    perPage: {
      type: Number,
      default: 10
    },
    enableFilter: {
      type: Boolean,
      default: false
    },
    filterPlaceholder: {
      type: String,
      default: 'Filter'
    },
    filterParam: {
      type: String,
      default: '?filter'
    }
  },
  watch: {
    endpoint: function() {
      this.endpoint_ = this.endpoint;
    },
    filter: function() {
      if (this.enableFilter) {
        this.endpoint_ = `${this.endpoint}${this.filterParam}=${this.filter}`;
      }
    }
  },
  methods: {
    updateData: function(data) {
      this.initialized = true;
      this.items = data.items;
      this.total = data._pagination.total_items;
    },
    update: function() {
      this.$refs.pagination.updateData();
    }
  }
}
</script>
