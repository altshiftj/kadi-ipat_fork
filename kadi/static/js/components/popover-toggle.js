Vue.component('popover-toggle', {
  props: {
    title: String,
    toggleClass: {
      type: String,
      default: 'btn btn-light'
    },
    width: {
      type: String,
      default: '350px'
    },
    placement: {
      type: String,
      default: 'right'
    },
    trigger: {
      type: String,
      default: 'focus'
    }
  },
  mounted: function() {
    $(this.$refs.popoverToggle).popover({
      html: true,
      title: `<strong>${this.title}</strong>`,
      content: () => $(this.$refs.popoverContent).html(),
    }).on('inserted.bs.popover', () => $('.popover').css('width', this.width));
  },
  template: `
    <div>
      <a :class="toggleClass"
         :data-placement="placement"
         :data-trigger="trigger"
         tabindex="0"
         data-toggle="popover"
         ref="popoverToggle">
        <slot name="toggle"></slot>
      </a>
      <div class="hidden" ref="popoverContent">
        <slot name="content"></slot>
      </div>
    </div>
  `
});
