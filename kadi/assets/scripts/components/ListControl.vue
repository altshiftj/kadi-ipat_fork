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
  <div class="row">
    <div class="col-md-8 mb-3 mb-md-0" v-show="hasPagination">
      <pagination-control :total="total" :per-page="perPage" @update-page="updatePage">
      </pagination-control>
    </div>

    <div class="col-md-4" :class="{'offset-md-8': !hasPagination}">
      <list-filter :list="list" :filter-props="filterProps" @filter-items="filterItems">
      </list-filter>
    </div>
  </div>
</template>

<script>
export default {
  props: {
    list: Array,
    total: Number,
    filterProps: Array,
    perPage: {
      type: Number,
      default: 10
    }
  },
  computed: {
    hasPagination: function() {
      return this.total > this.perPage;
    }
  },
  methods: {
    updatePage: function(page) {
      this.$emit('update-page', page);
    },
    filterItems: function(items) {
      this.$emit('filter-items', items);
    }
  }
};
</script>
