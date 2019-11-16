<template>
  <span>{{ moment.utc(timestamp).local().format(format) }}</span>
</template>

<script>
import moment from 'moment';

export default {
  props: {
    timestamp: String,
    format: {
      type: String,
      default: 'MMMM D, YYYY, HH:mm:ss'
    }
  },
  libs: {
    moment: moment
  }
};
</script>
