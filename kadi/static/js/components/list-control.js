Vue.component('list-control', {
  props: {
    list: Array,
    paginatedList: Array,
    filterProps: Array,
    perPage: {
      type: Number,
      default: 10
    }
  },
  methods: {
    updatePage(page) {
      this.$emit('update-page', page);
    },
    filterItems(items) {
      this.$emit('filter-items', items);
    }
  },
  template: `
    <div class="row justify-content-between">
      <div class="col-md-9">
        <pagination-control :list="paginatedList"
                            :per-page="perPage"
                            @update-page="updatePage">
        </pagination-control>
      </div>
      <div class="col-md-3">
        <list-filter :list="list"
                     :filter-props="filterProps"
                     @filter-items="filterItems">
        </list-filter>
      </div>
    </div>
  `
});
