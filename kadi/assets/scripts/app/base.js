import Visibility from 'visibilityjs';

$(() => {
  $('.kadi-logo').one('animationiteration webkitAnimationIteration', function() {
    $(this).css('animation', 'none');
  });

  if (kadi.js_resources.user_is_active) {
    $('#base-search-type').on('change', event => {
      $('#base-search-form').prop('action', `/${event.target.value}`)
    });
  }
});

const notificationAlerts = new Vue({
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
        this.$el.scrollIntoView(false);
      }
    }
  }
});

kadi.alert = notificationAlerts.alert;

if (kadi.js_resources.user_is_active) {
  const notificationToasts = new Vue({
    el: '#notification-toasts',
    data: {
      notifications: []
    },
    methods: {
      getNotifications: function(scrollTo=true) {
        $.ajax(kadi.js_resources.notifications_endpoint).done(data => {
          this.notifications = data;

          if (scrollTo) {
            this.$nextTick(() => {
              if (this.notifications.length > 0) {
                this.$el.scrollIntoView(false);
              }
            });
          }
        });
      }
    },
    mounted: function() {
      Visibility.every(5000, () => {
        this.getNotifications(false);
      });
      this.getNotifications(false);
    }
  });

  kadi.getNotifications = notificationToasts.getNotifications;
}
