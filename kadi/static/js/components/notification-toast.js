Vue.component('notification-toast', {
  props: {
    notification: Object
  },
  methods: {
    dismiss: function() {
      $.ajax({
        url: this.notification._actions.dismiss,
        method: 'DELETE'
      });
    }
  },
  mounted: function() {
    const toast = $(this.$refs.notification);
    toast.toast('show');
  },
  template: `
    <div class="toast" data-autohide="false" ref="notification">
      <div class="toast-header bg-primary">
        <span class="mr-auto">{$ notification.data.title $}</span>
        <button type="button" class="ml-2 close" data-dismiss="toast" @click="dismiss(notification)">
          &times;
        </button>
      </div>
      <div class="toast-body">
        <span v-html="notification.data.body"></span>
        <br>
        <small class="text-muted float-right mb-2 mt-1">
          <from-now :timestamp="notification.created_at"></from-now>
        </small>
      </div>
    </div>
  `
});
