$(() => $('#new-template').kadiSubmissionForm('.submit-button'));

var vm = new Vue({
  el: '#vm',
  data: {
    name: kadi.js_resources.name,
    extras: kadi.js_resources.extras,
    currentTemplate: kadi.js_resources.current_template,
    templates: [],
    filteredTemplates: [],
    page: 1,
    perPage: 10,
    minFields: 3,
    copyTemplate: false,
    initialized: false
  },
  methods: {
    loadTemplate(template) {
      this.currentTemplate = template.id;

      $.ajax(template._links.self)
      .done(data => {
        this.name = data.name;
        this.extras = [];
        data.data.forEach(entry => this.$refs.extraFields.addField(entry.key, entry.value, entry.unit, entry.type));
      })
      .fail(xhr => kadi.alerts.alert('Error loading template.', {xhr: xhr, type: 'danger'}));
    },
    removeTemplate(template) {
      $.ajax({
        url: template._actions.remove,
        method: 'DELETE',
      })
      .done(() => kadi.removeFromList(this.templates, template))
      .fail(xhr => kadi.alerts.alert('Error removing template.', {xhr: xhr, type: 'danger'}));
    },
    newTemplate() {
      this.name = ' ';
      this.currentTemplate = null;
      this.extras = [];
      for (let i = 0; i < this.minFields; i++) {
        this.$refs.extraFields.addField();
      }
    },
  },
  computed: {
    paginatedTemplates: function() {
      return kadi.paginateList(this.filteredTemplates, this.page, this.perPage);
    }
  },
  mounted: function() {
    if (this.currentTemplate === null) {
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
