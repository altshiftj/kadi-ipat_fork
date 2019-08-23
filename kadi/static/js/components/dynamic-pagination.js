Vue.component('dynamic-pagination', {
  data: function() {
    return {
      page: 1,
      loading: false,
      timeoutHandle: null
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
      if (this.timeoutHandle !== null) {
        clearTimeout(this.timeoutHandle);
      }

      this.timeoutHandle = setTimeout(() => {
        this.loading = true;
        this.xhr = $.ajax({
          url: this.endpoint,
          data: $.extend({page: this.page, per_page: this.perPage}, this.args)
        })
        .done(data => {
          this.loading = false;
          this.xhr = null;
          this.$emit('update-data', data);
        })
        .fail(xhr => kadi.alerts.alert('Error updating data.', {xhr: xhr, scrollTo: false}));
      }, 750);
    }
  },
  template: `
    <div>
      <pagination-control :total="total"
                          :per-page="perPage"
                          @update-page="updatePage">
        <template v-slot:additional>
          <i class="fa fa-circle-notch fa-spin ml-4 align-self-center" v-if="loading"></i>
        </template>
      </pagination-control>
    </div>
  `
});
