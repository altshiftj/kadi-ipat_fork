Vue.component('popover-toggle', {
  props: {
    title: {
      type: String,
      default: null
    },
    toggleClass: {
      type: String,
      default: 'btn btn-light'
    },
    width: {
      type: String,
      default: '300px'
    },
    placement: {
      type: String,
      default: 'right'
    },
    trigger: {
      type: String,
      default: 'focus'
    },
    closePopoverId: {
      type: String,
      default: 'close-popover'
    }
  },
  mounted: function() {
    $(this.$refs.popoverToggle).popover({
      html: true,
      title: () => $(this.$refs.popoverTitle).html(),
      content: () => $(this.$refs.popoverContent).html(),
    }).on('inserted.bs.popover', () => $('.popover').css('width', this.width));

    $(document).on('click', '#' + this.closePopoverId, () => $(this.$refs.popoverToggle).popover('hide'));
  },
  template: `
    <span>
      <a :class="toggleClass"
         :data-placement="placement"
         :data-trigger="trigger"
         tabindex="0"
         data-toggle="popover"
         ref="popoverToggle">
        <slot name="toggle"></slot>
      </a>

      <span class="hidden" ref="popoverContent">
        <slot name="content"></slot>
      </span>

      <span class="hidden" ref="popoverTitle">
        <slot name="title">
          <span class="d-flex justify-content-between align-items-center" v-if="title || trigger === 'click'">
            <strong>{$ title $}</strong>
            <button :id="closePopoverId" class="btn btn-link text-muted p-0" v-if="trigger === 'click'">
              <i class="fa fa-times"></i>
            </button>
          </span>
        </slot>
      </span>
    </span>
  `
});
