<template>
  <span class="vue-comp-container">
    <popover-toggle trigger="hover" toggle-class="" placement="bottom">
      <template v-slot:toggle>
        <a :href="url">
          <strong>{{ displayname }}</strong>
        </a>
      </template>

      <template v-slot:content>
        <span class="row">
          <span :class="{'col-lg-4': image}">
            <img class="img-thumbnail rounded" :src="image + '?ts=' + timestamp" v-if="image" width="75">
          </span>

          <span :class="{'col-lg-8': image, 'col-lg-12': !image}">
            <strong>{{ displayname }}</strong>
            <br>
            <p>@{{ username }}</p>
            <span class="text-muted">{{ type }} account</span>
          </span>
        </span>
      </template>
    </popover-toggle>
  </span>
</template>

<script>
export default {
  props: {
    displayname: String,
    username: String,
    type: String,
    url: String,
    timestamp: String,
    image: {
      type: String,
      default: null
    }
  }
};
</script>

<style scoped>
  .vue-comp-container {
    margin-right: -3px;
  }
</style>
