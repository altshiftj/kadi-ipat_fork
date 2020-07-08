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
  <div class="input-group input-group-sm" v-if="list.length > 1">
    <input id="filter-input" type="text" class="form-control" placeholder="Filter" v-model="filter">
    <clear-button input-id="filter-input" :input="filter" :small="true" @clear-input="filter = ''"></clear-button>
  </div>
</template>

<script>
export default {
  data() {
    return {
      filter: '',
    };
  },
  props: {
    list: Array,
    filterProps: Array,
  },
  methods: {
    getFilteredItems() {
      const filter = this.filter.toLowerCase().trim();
      if (filter === '') {
        return this.list;
      }

      const filteredItems = [];
      this.list.slice().forEach((item) => {
        for (const prop of this.filterProps) {
          if (kadi.utils.getProp(item, prop).toLowerCase().includes(filter)) {
            filteredItems.push(item);
            break;
          }
        }
      });
      return filteredItems;
    },
  },
  watch: {
    list() {
      this.$emit('filter-items', this.getFilteredItems());
    },
    filter: {
      immediate: true,
      handler() {
        this.$emit('filter-items', this.getFilteredItems());
      },
    },
  },
};
</script>
