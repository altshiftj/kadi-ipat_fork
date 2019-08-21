Vue.component('list-control', {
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
  },
  template: `
    <div class="row justify-content-between">
      <div class="col-lg-9">
        <pagination-control :total="total"
                            :per-page="perPage"
                            @update-page="updatePage">
        </pagination-control>
      </div>
      <div class="col-lg-3">
        <list-filter :list="list"
                     :filter-props="filterProps"
                     @filter-items="filterItems">
        </list-filter>
      </div>
    </div>
  `
});
