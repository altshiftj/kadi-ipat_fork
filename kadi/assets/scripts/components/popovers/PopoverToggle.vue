<template>
  <!-- Prevent newlines from getting rendered as space. -->
  <span><!--
 --><a :class="toggleClass" tabindex="0" data-toggle="popover" ref="popoverToggle"><!--
   --><slot name="toggle"></slot><!--
 --></a><!--

 --><span class="hidden" ref="popoverContent"><!--
   --><slot name="content"></slot><!--
 --></span><!--

 --><span class="hidden" ref="popoverTitle"><!--
   --><slot name="title"><!--
     --><span class="d-flex justify-content-between align-items-center" v-if="title || trigger === 'click'"><!--
       --><strong>{{ title }}</strong><!--
       --><button :id="closePopoverId" class="btn btn-link text-muted p-0" v-if="trigger === 'click'"><!--
         --><i class="fa fa-times"></i><!--
       --></button><!--
     --></span><!--
   --></slot><!--
 --></span><!--
--></span>
</template>

<script>
export default {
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
    },
    container: {
      type: String,
      default: 'body'
    },
  },
  mounted: function() {
    const vm = this;

    $(vm.$refs.popoverToggle).popover({
      container: this.container,
      placement: this.placement,
      trigger: this.trigger,
      html: true,
      title: () => $(vm.$refs.popoverTitle).html(),
      content: () => $(vm.$refs.popoverContent).html(),
    }).on('inserted.bs.popover', function() {
      $($(this).data('bs.popover').getTipElement()).css('width', vm.width);
    });

    if (this.trigger === 'click') {
      $(document).on('click', '#' + vm.closePopoverId, () => $(vm.$refs.popoverToggle).popover('hide'));
    }
  }
};
</script>
