$(() => $('#new-record').kadiSubmissionForm());

var vm = new Vue({
  el: '#vm',
  data: {
    title: kadi.js_resources.title,
    extras: kadi.js_resources.extras,
    templates: [],
    initialized: false,
    resetState: false
  },
  methods: {
    loadTemplate(event) {
      const url = event.target.value;
      if (url !== '') {
        $.ajax(url)
        .done(data => this.fillTemplate(data))
        .fail(xhr => kadi.alerts.alert('Error loading template.', {xhr: xhr, type: 'danger'}));
      } else {
        this.extras = [];
        this.resetState = !this.resetState;
      }
    },
    fillTemplate(data) {
      this.extras = [];

      data.data.forEach(entry => {
        const value = entry.value === null ? '' : entry.value;
        this.extras.push({
          key: {value: entry.key, errors: []},
          value: {value: value, errors: []},
          type: {value: entry.type, errors: []}
        });
      });
    }
  },
  mounted: function() {
    $.ajax(kadi.js_resources.get_metadata_templates_endpoint)
    .done(data => {
      this.templates = data;
      this.initialized = true;
      this.resetState = !this.resetState;
    }).fail(xhr => kadi.alerts.alert('Error loading templates.', {xhr: xhr, type: 'danger'}));
  }
});
