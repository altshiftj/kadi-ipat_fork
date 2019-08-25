Vue.component('clipboard-button', {
  props: {
    content: String,
    tooltip: {
      type: Boolean,
      default: true
    },
    classes: {
      type: String,
      default: ''
    }
  },
  methods: {
    copy: function() {
      const textArea = document.createElement('textarea');
      textArea.value = this.content;
      document.body.appendChild(textArea);
      textArea.focus();
      textArea.select();
      document.execCommand('copy');
      document.body.removeChild(textArea);
    }
  },
  mounted: function() {
    if (this.tooltip) {
      $(this.$refs.trigger).tooltip({title: 'Copy to clipboard'});
    }
  },
  template: `
    <button class="btn" :class="classes" ref="trigger" @click="copy">
      <slot>
        <i class="fas fa-copy"></i>
      </slot>
    </button>
  `
});
