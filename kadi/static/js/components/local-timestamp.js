Vue.component('local-timestamp', {
  props: {
    timestamp: String,
    format: {
      type: String,
      default: 'MMMM D, YYYY, HH:mm:ss'
    }
  },
  template: '<span>{$ moment.utc(timestamp).local().format(format) $}</span>'
});
