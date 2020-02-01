<template>
  <a class="vue-comp-container" ref="mailto" href="mailto:admin@localhost.localdomain">
    <strong v-if="title">{{ title }}</strong>
    <strong class="text-primary" v-if="!title">
      {{ name }}<i class="fa fa-at"></i>{{ domain }}
    </strong>
  </a>
</template>

<script>
export default {
  props: {
    name: String,
    domain: String,
    title: {
      type: String,
      default: ''
    }
  },
  mounted: function() {
    $(this.$refs.mailto).attr('href', `mailto:${this.name}@${this.domain}`);
  }
};
</script>

<style scoped>
  .vue-comp-container {
    margin-right: -3px;
  }
</style>
