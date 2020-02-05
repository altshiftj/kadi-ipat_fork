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
