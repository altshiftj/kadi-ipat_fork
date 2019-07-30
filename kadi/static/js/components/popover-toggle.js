Vue.component('popover-toggle', {
  props: {
    title: String
  },
  mounted: function() {
    $(this.$refs.popoverToggle).popover({
      html: true,
      title: `<strong>${this.title}</strong>`,
      content: () => $(this.$refs.popoverContent).html()
    });
  },
  template: `
    <div>
      <a class="btn btn-light"
         tabindex="0"
         data-toggle="popover"
         data-trigger="focus"
         data-placement="right"
         ref="popoverToggle">
        <slot name="toggle"></slot>
      </a>
      <div class="hidden" ref="popoverContent">
        <slot name="content"></slot>
      </div>
    </div>
  `
});
