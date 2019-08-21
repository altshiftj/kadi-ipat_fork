$(() => {
  $('#new-record').kadiSubmissionForm();

  $('#select-template').kadiSelect2(kadi.js_resources.select_metadata_templates_endpoint, {
    placeholder: 'Select a metadata template...'
  });

  $('#select-template').on('select2:select', event => vm.loadTemplate(event.params.data.endpoint));
});

var vm = new Vue({
  el: '#vm',
  data: {
    title: kadi.js_resources.title,
    description: kadi.js_resources.description,
    extras: kadi.js_resources.extras,
    minFields: 3,
    initialized: false
  },
  methods: {
    loadTemplate: function(endpoint) {
      $.ajax(endpoint)
      .done(data => {
        this.extras = [];
        data.data.forEach(entry => this.$refs.extraFields.addField(entry.key, entry.value, entry.unit, entry.type));
      })
      .fail(xhr => kadi.alerts.alert('Error loading template.', {xhr: xhr, type: 'danger'}));
    }
  },
  mounted: function() {
    if (this.extras.length === 0) {
      for (let i = this.extras.length; i < this.minFields; i++) {
        this.$refs.extraFields.addField();
      }
    }
  }
});
