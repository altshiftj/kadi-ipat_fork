$(() => $('#new-template').kadiSubmissionForm('.submit-button'));

var vm = new Vue({
  el: '#vm',
  data: {
    name: kadi.js_resources.name,
    extras: kadi.js_resources.extras,
    currentTemplate: kadi.js_resources.current_template,
    copyTemplate: false,
    minFields: 3,
    templates: [],
    total: 0,
    perPage: 10,
    initialized: false
  },
  methods: {
    updateData: function(data) {
      this.templates = data.items;
      this.total = data._pagination.total_items;
    },

    loadTemplate: function(template) {
      this.currentTemplate = template.id;

      $.ajax(template._links.self)
      .done(data => {
        this.name = data.name;
        this.extras = [];
        data.data.forEach(entry => this.$refs.extraFields.addField(entry.key, entry.value, entry.unit, entry.type));
      })
      .fail(xhr => kadi.alerts.alert('Error loading template.', {xhr: xhr, type: 'danger'}));
    },

    removeTemplate: function(template) {
      kadi.confirm(`Are you sure you want to remove '${template.name}'?`, () => {
        $.ajax({
          url: template._actions.remove,
          method: 'DELETE',
        })
        .done(() => this.$refs.pagination.updateData())
        .fail(xhr => kadi.alerts.alert('Error removing template.', {xhr: xhr, type: 'danger'}));
      });
    },

    newTemplate: function() {
      // Avoids the HTML validation error since the field is required.
      this.name = ' ';
      this.currentTemplate = null;
      this.extras = [];
      for (let i = 0; i < this.minFields; i++) {
        this.$refs.extraFields.addField();
      }
    },
  },
  mounted: function() {
    if (this.currentTemplate === null) {
      for (let i = this.extras.length; i < this.minFields; i++) {
        this.$refs.extraFields.addField();
      }
    }

    $.ajax({
      url: kadi.js_resources.get_metadata_templates_endpoint,
      data: {per_page: this.perPage}
    })
    .done(data => {
      this.templates = data.items;
      this.total = data._pagination.total_items;
      this.initialized = true;
    }).fail(xhr => kadi.alerts.alert('Error loading templates.', {xhr: xhr, type: 'danger'}));
  }
});
