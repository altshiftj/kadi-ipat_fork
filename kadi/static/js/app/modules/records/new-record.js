$(() => $('#new-record').kadiSubmissionForm());

var vm = new Vue({
  el: '#vm',
  data: {
    title: kadi.js_resources.title,
    extras: kadi.js_resources.extras,
    description: kadi.js_resources.description,
    templates: [],
    minFields: 3,
    initialized: false
  },
  methods: {
    addField(key='', value='', type='str') {
      this.extras.push({
        key: {value: key, errors: []},
        value: {value: value, errors: []},
        type: {value: type, errors: []}
      });
    },
    loadTemplate(event) {
      const url = event.target.value;
      if (url !== '') {
        $.ajax(url)
        .done(data => {
          this.extras = [];
          data.data.forEach(entry => {
            this.addField(entry.key, entry.value === null ? '' : entry.value, entry.type);
          });
        })
        .fail(xhr => kadi.alerts.alert('Error loading template.', {xhr: xhr, type: 'danger'}));
      } else {
        this.extras = [];
        for (let i = 0; i < this.minFields; i++) {
          this.addField();
        }
      }
    }
  },
  mounted: function() {
    for (let i = this.extras.length; i < this.minFields; i++) {
      this.addField();
    }

    $.ajax(kadi.js_resources.get_metadata_templates_endpoint)
    .done(data => {
      this.templates = data;
      this.initialized = true;
    }).fail(xhr => kadi.alerts.alert('Error loading templates.', {xhr: xhr, type: 'danger'}));
  }
});
