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
  <div class="input-group" v-if="list.length > 1">
    <input class="form-control form-control-sm" type="search" placeholder="Filter" v-model="filterQuery">

    <div class="input-group-append">
      <button type="button" class="btn btn-sm btn-light clear-btn" @click="clearQuery">
        <i class="fas fa-times"></i>
      </button>
    </div>
  </div>
</template>

<script>
export default {
  data: function() {
    return {
      filterQuery: ''
    }
  },
  props: {
    list: Array,
    filterProps: Array
  },
  methods: {
    getFilteredItems: function() {
      const filterQuery = this.filterQuery.toLowerCase().trim();
      if (filterQuery === '') {
        return this.list;
      }

      const filteredItems = [];
      this.list.slice().forEach(item => {
        for (let prop of this.filterProps) {
          if (kadi.utils.getProp(item, prop).toLowerCase().includes(filterQuery)) {
            filteredItems.push(item);
            break;
          }
        }
      });
      return filteredItems;
    },
    clearQuery: function() {
      this.filterQuery = '';
    }
  },
  watch: {
    list: function() {
      this.$emit('filter-items', this.getFilteredItems());
    },
    filterQuery: {
      immediate: true,
      handler: function() {
        this.$emit('filter-items', this.getFilteredItems());
      }
    }
  }
};
</script>
