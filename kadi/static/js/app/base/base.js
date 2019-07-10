var notificationAlertsVm = new Vue({
  el: '#notification-alerts',
  data: {
    alerts: []
  },
  methods: {
    alert: function(message, options) {
      const settings = $.extend({
        xhr: null,
        type: 'info',
        timeout: 10000
      }, options);

      if (settings.xhr !== null) {
        if (settings.xhr.status !== 0) {
          message = `${message} (${settings.xhr.status})`;
        } else {
          return;
        }
      }
      this.alerts.push({
        id: this.alerts.length,
        message: message,
        type: settings.type,
        timeout: settings.timeout
      });
      document.getElementById('notification-alerts').scrollIntoView(false);
    }
  }
});
