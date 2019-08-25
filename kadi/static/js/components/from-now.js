Vue.component('from-now', {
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
  },
  template: '<span>{$ fromNow $}</span>'
});
