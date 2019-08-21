Vue.component('dynamic-pagination', {
  data: function() {
    return {
      page: 1
    }
  },
  props: {
    endpoint: String,
    total: Number,
    args: {
      type: Object,
      default: () => {}
    },
    perPage: {
      type: Number,
      default: 10
    }
  },
  methods: {
    updatePage: function(page) {
      this.page = page;
      this.updateData();
    },
    updateData: function() {
      $.ajax({
        url: this.endpoint,
        data: $.extend({page: this.page, per_page: this.perPage}, this.args)
      })
      .done(data => this.$emit('update-data', data))
      .fail(xhr => this.$emit('error', 'Error updating data.', xhr));
    }
  },
  template: `
    <pagination-control :total="total"
                        :per-page="perPage"
                        @update-page="updatePage">
    </pagination-control>
  `
});
