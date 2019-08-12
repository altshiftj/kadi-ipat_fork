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
    tokens: [],
    token: kadi.js_resources.token,
    filteredTokens: [],
    page: 1,
    perPage: 10,
    initialized: false
  },
  methods: {
    removeToken(token) {
      $.ajax({
        url: token._actions.remove,
        method: 'DELETE',
      })
      .done(() => kadi.removeFromList(this.tokens, token))
      .fail(xhr => kadi.alerts.alert('Error removing access token.', {xhr: xhr, type: 'danger'}));
    }
  },
  computed: {
    paginatedTokens: function() {
      return kadi.paginateList(this.filteredTokens, this.page, this.perPage);
    }
  },
  mounted: function() {
    $.ajax(kadi.js_resources.get_access_tokens_endpoint)
    .done(data => {
      this.tokens = data;
      this.initialized = true;
    }).fail(xhr => kadi.alerts.alert('Error loading access tokens.', {xhr: xhr, type: 'danger'}));
  }
});
