<template>
  <div class="row justify-content-between">
    <div class="col-md-6 mb-3 mb-md-0" v-show="total > perPage">
      <pagination-control :total="total" :per-page="perPage" @update-page="updatePage">
      </pagination-control>
    </div>

    <div class="col-md-6">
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
