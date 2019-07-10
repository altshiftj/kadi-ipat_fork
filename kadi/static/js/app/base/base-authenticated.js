$(function() {
  $('#nav-search-type').on('change', event => $('#nav-search-form').prop('action', `/${event.target.value}`));
});

var notificationToastsVm = new Vue({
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
    // For now, polling should suffice. If possible, WebSockets should be used later.
    setInterval(() => this.getNotifications(), 5000);
  }
});
