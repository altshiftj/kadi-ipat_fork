$(function() {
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
    initialized: false
  },
  methods: {
    removeToken(token) {
      $.ajax({
        url: token._actions.remove,
        method: 'DELETE',
      })
      .done(() => kadi.removeFromList(token, this.tokens))
      .fail(xhr => notificationAlertsVm.alert('Error removing access token', {xhr: xhr, type: 'danger'}));
    }
  },
  mounted: function() {
    $.ajax(kadi.js_resources.get_access_tokens_endpoint)
    .done(data => {
      this.tokens = data;
      this.initialized = true;
    }).fail(xhr => notificationAlertsVm.alert('Error loading access token', {xhr: xhr, type: 'danger'}));
  }
});
