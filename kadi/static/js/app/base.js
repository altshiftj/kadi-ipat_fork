kadi.alerts = new Vue({
  el: '#notification-alerts',
  data: {
    alerts: []
  },
  methods: {
    alert: function(message, options) {
      const settings = $.extend({
        xhr: null,
        type: 'info',
        timeout: 5000,
        scrollTo: false
      }, options);

      if (settings.xhr !== null) {
        if (settings.xhr.status !== 0) {
          message = `${message} (${settings.xhr.status})`;
        } else {
          return;
        }
      }
      this.alerts.push({
        message: message,
        type: settings.type,
        timeout: settings.timeout
      });

      if (settings.scrollTo) {
        document.getElementById('notification-alerts').scrollIntoView(false);
      }
    }
  }
});

if (kadi.js_resources.is_authenticated) {
  $(function() {
    $('#nav-search-type').on('change', event => $('#nav-search-form').prop('action', `/${event.target.value}`));
  });

  kadi.notifications = new Vue({
    el: '#notification-toasts',
    data: {
      notifications: []
    },
    methods: {
      getNotifications: function(scrollTo=false) {
        $.ajax(kadi.js_resources.notifications_endpoint).done(data => {
          this.notifications = data;

          if (scrollTo) {
            this.$nextTick(() => {
              const len = this.notifications.length;
              if (len > 0) {
                 document.getElementById('notification-toasts').scrollIntoView(false);
              }
            });
          }
        });
      }
    },
    mounted: function() {
      this.getNotifications();
      // For now, polling should suffice. If possible, something like WebSockets should be used later.
      setInterval(() => this.getNotifications(), 5000);
    }
  });
}
