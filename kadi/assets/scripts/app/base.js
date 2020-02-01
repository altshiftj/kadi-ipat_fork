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
        $('#notification-alerts')[0].scrollIntoView(false);
      }
    }
  }
});

if (kadi.js_resources.user_is_active) {
  kadi.notifications = new Vue({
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
                $('#notification-toasts')[0].scrollIntoView(false);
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
}
