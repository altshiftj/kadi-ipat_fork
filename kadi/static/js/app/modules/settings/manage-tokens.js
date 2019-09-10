$(() => {
  const tomorrow = new Date();
  tomorrow.setDate(tomorrow.getDate() + 1);

  $('#expires_at').datepicker({
    format: 'MM dd, yyyy',
    autoclose: true,
    startDate: tomorrow
  });
});

var vm = new Vue({
  el: '#vm',
  data: {
    token: kadi.js_resources.token,
    tokens: [],
    total: 0,
    perPage: 10,
    initialized: false
  },
  methods: {
    updateData: function(data) {
      this.initialized = true;
      this.tokens = data.items;
      this.total = data._pagination.total_items;
    },
    removeToken: function(token) {
      kadi.confirm(`Are you sure you want to remove '${token.name}'?`, () => {
        this.$set(token, 'disabled', true);
        $.ajax({
          url: token._actions.remove,
          method: 'DELETE',
        })
        .done(() => this.$refs.pagination.updateData())
        .fail(xhr => {
          kadi.alerts.alert('Error removing access token.', {xhr: xhr});
          token.disabled = false;
        });
      });
    }
  },
  mounted: function() {
    this.$refs.pagination.updateData();
  }
});
