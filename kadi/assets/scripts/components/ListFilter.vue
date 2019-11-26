<template>
  <div class="input-group" v-if="list.length > 1">
    <input class="form-control form-control-sm" type="search" placeholder="Filter" v-model="filterQuery">

    <div class="input-group-append">
      <button type="button" class="btn btn-sm btn-light clear-btn" @click="clearQuery">
        <i class="fa fa-times"></i>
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
    filterData: function() {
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
      this.$emit('filter-items', this.filterData(this.list));
    },
    filterQuery: {
      immediate: true,
      handler: function() {
        this.$emit('filter-items', this.filterData(this.list));
      }
    }
  }
};
</script>
