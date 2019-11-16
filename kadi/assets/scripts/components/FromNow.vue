<template>
  <span>{{ fromNow }}</span>
</template>

<script>
import moment from 'moment';

export default {
  data: function() {
    return {
      fromNow: null
    }
  },
  props: {
    timestamp: String,
    interval: {
      type: Number,
      default: 60000
    }
  },
  methods: {
    updateTimestamp: function() {
      this.fromNow = moment.utc(this.timestamp).fromNow();
    }
  },
  watch: {
    timestamp: function() {
      this.updateTimestamp();
    }
  },
  mounted: function() {
    this.updateTimestamp();
    setInterval(() => this.updateTimestamp(), this.interval);
  }
};
</script>
