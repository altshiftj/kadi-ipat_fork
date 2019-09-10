Vue.component('submission-form', {
  props: {
    selector: {
      type: String,
      default: '#submit'
    },
    action: {
      type: String,
      default: ''
    },
    method: {
      type: String,
      default: 'post'
    },
    enctype: {
      type: String,
      default: 'application/x-www-form-urlencoded'
    },
    classes: {
      type: String,
      default: ''
    }
  },
  mounted: function() {
    const form = $(this.$refs.form);
    form.submit(() => form.find(this.selector).prop('disabled', true));
  },
  template: `
    <form :action="action" :method="method" :enctype="enctype" :class="classes" ref="form">
      <slot></slot>
    </form>
  `
});
