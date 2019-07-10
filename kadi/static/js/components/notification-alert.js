Vue.component('notification-alert', {
  data: function() {
    return {
      icon: null,
      visible: true,
      color: null
    }
  },
  props: {
    message: String,
    type: {
      type: String,
      default: 'info'
    },
    timeout: {
      type: Number,
      default: 10000
    }
  },
  mounted: function() {
    if (this.timeout !== null) {
      setTimeout(() => {
        this.visible = false,
        this.$emit('timeout');
      }, this.timeout);
    }

    this.color = this.type;

    const types = ['primary', 'secondary', 'success', 'danger', 'warning', 'info', 'light'];
    if (types.indexOf(this.type) === -1) {
      this.color = 'info';
    }

    if (this.color === 'info') {
      this.icon = 'exclamation-circle';
    } else if (this.color === 'danger') {
      this.icon = 'times-circle';
    } else if (this.color === 'warning') {
      this.icon = 'exclamation-triangle';
    } else if (this.color === 'success') {
      this.icon = 'check-circle';
    }
  },
  template: `
    <div v-if="visible">
      <div class="alert fade show" :class="'alert-' + color">
        <i class="fa" :class="'fa-' + icon" v-if="icon"></i>
        {$ message $}
      </div>
    </div>
  `
});
