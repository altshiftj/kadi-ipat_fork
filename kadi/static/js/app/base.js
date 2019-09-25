kadi.alerts = new Vue({
  el: '#notification-alerts',
  data: {
    alerts: []
  },
  methods: {
    alert: function(message, options) {
      const settings = $.extend({
        xhr: null,
        type: 'danger',
        timeout: 5000,
        scrollTo: true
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

if (kadi.js_resources.user_is_active) {
  $(() => $('#nav-search-type').on('change', event => $('#nav-search-form').prop('action', `/${event.target.value}`)));

  kadi.notifications = new Vue({
    el: '#notification-toasts',
    data: {
      notifications: [],
      interval: 5000
    },
    methods: {
      getNotifications: function(options) {
        const settings = $.extend({
          scrollTo: true,
          resetInterval: true
        }, options);

        if (settings.resetInterval) {
          this.interval = 5000;
        } else if (this.interval < 30000) {
          this.interval += 1000;
        }

        $.ajax(kadi.js_resources.notifications_endpoint).done(data => {
          this.notifications = data;

          if (settings.scrollTo) {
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
      // For now, polling should suffice. If possible, something like WebSockets should be used later.
      const _getNotifications = () => {
        this.getNotifications({resetInterval: false, scrollTo: false});
        setTimeout(_getNotifications, this.interval);
      }

      _getNotifications();
    }
  });
}
