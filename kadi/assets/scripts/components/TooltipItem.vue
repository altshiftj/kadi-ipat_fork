<template>
  <span data-toggle="tooltip" ref="tooltip">
    <slot></slot>
  </span>
</template>

<script>
export default {
  props: {
    title: String,
    container: {
      type: String,
      default: 'body'
    },
    placement: {
      type: String,
      default: 'bottom'
    }
  },
  mounted: function() {
    $(this.$refs.tooltip).tooltip({
      container: this.container,
      placement: this.placement,
      title: this.title
    });
  }
};
</script>
