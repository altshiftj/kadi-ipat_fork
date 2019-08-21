$(() => {
  $('#access-token').kadiSubmissionForm();

  const tomorrow = new Date();
  tomorrow.setDate(tomorrow.getDate() + 1);

  $('#expires_at').datepicker({
    format: 'MM dd, yyyy',
    autoclose: true,
    startDate: tomorrow
  });

  if (kadi.js_resources.token) {
    $('#copy-token').kadiClipboard(kadi.js_resources.token);
  }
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
      this.tokens = data.items;
      this.total = data._pagination.total_items;
    },
    removeToken: function(token) {
      kadi.confirm(`Are you sure you want to remove '${token.name}'?`, () => {
        $.ajax({
          url: token._actions.remove,
          method: 'DELETE',
        })
        .done(() => this.$refs.pagination.updateData())
        .fail(xhr => kadi.alerts.alert('Error removing access token.', {xhr: xhr, type: 'danger'}));
      });
    }
  },
  mounted: function() {
    $.ajax({
      url: kadi.js_resources.get_access_tokens_endpoint,
      data: {per_page: this.perPage}
    })
    .done(data => {
      this.tokens = data.items;
      this.total = data._pagination.total_items;
      this.initialized = true;
    }).fail(xhr => kadi.alerts.alert('Error loading access tokens.', {xhr: xhr, type: 'danger'}));
  }
});
