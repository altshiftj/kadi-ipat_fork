$(() => {
  const tomorrow = new Date();
  tomorrow.setDate(tomorrow.getDate() + 1);

  $('#expires_at').datepicker({
    format: 'MM dd, yyyy',
    autoclose: true,
    startDate: tomorrow
  });
});

new Vue({
  el: '#vm',
  data: {
    token: kadi.js_resources.token,
    tokens: [],
    scopes: {},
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
      kadi.utils.confirm(`Are you sure you want to remove '${token.name}'?`, () => {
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
    },
    checkAllScopes: function(model, event) {
      for (action in this.scopes[model]) {
        this.scopes[model][action].checked = event.target.checked;
      }
    },
    allScopesChecked: function(model) {
      for (action in this.scopes[model]) {
        if (!this.scopes[model][action].checked) {
          return false;
        }
      }
      return true;
    }
  },
  mounted: function() {
    this.$refs.pagination.updateData();

    $.ajax(kadi.js_resources.scopes_endpoint)
    .done(data => {
      const scopes = {};
      for (model in data) {
        scopes[model] = {};
        data[model].forEach(action => scopes[model][action] = {checked: false});
      }
      this.scopes = scopes;
    })
    .fail(xhr => kadi.alerts.alert('Error loading scopes.', {xhr: xhr}));
  }
});
