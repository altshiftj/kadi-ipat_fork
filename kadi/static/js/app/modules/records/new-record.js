$(() => $('#new-record').kadiSubmissionForm());

var vm = new Vue({
  el: '#vm',
  data: {
    title: kadi.js_resources.title,
    description: kadi.js_resources.description,
    extras: kadi.js_resources.extras,
    templates: [],
    minFields: 3,
    initialized: false
  },
  methods: {
    loadTemplate(event) {
      const url = event.target.value;
      if (url !== '') {
        $.ajax(url)
        .done(data => {
          this.extras = [];
          data.data.forEach(entry => this.$refs.extraFields.addField(entry.key, entry.value, entry.unit, entry.type));
        })
        .fail(xhr => kadi.alerts.alert('Error loading template.', {xhr: xhr, type: 'danger'}));
      } else {
        this.extras = [];
        for (let i = 0; i < this.minFields; i++) {
          this.$refs.extraFields.addField();
        }
      }
    }
  },
  mounted: function() {
    if (this.extras.length === 0) {
      for (let i = this.extras.length; i < this.minFields; i++) {
        this.$refs.extraFields.addField();
      }
    }

    $.ajax(kadi.js_resources.get_metadata_templates_endpoint)
    .done(data => {
      this.templates = data;
      this.initialized = true;
    }).fail(xhr => kadi.alerts.alert('Error loading templates.', {xhr: xhr, type: 'danger'}));
  }
});
