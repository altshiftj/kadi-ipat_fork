$(() => $('#new-template').kadiSubmissionForm());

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
    initialized: false,
    resetState: false,
  },
  methods: {
    removeTemplate(template) {
      $.ajax({
        url: template._actions.remove,
        method: 'DELETE',
      })
      .done(() => kadi.removeFromList(template, this.templates))
      .fail(xhr => kadi.alerts.alert('Error removing template.', {xhr: xhr, type: 'danger'}));
    },
    loadTemplate(template) {
      this.currentTemplate = template.id;

      $.ajax(template._links.self)
      .done(data => this.fillTemplate(data))
      .fail(xhr => kadi.alerts.alert('Error loading template.', {xhr: xhr, type: 'danger'}));
    },
    fillTemplate(data) {
      this.name = data.name;
      this.extras = [];

      data.data.forEach(entry => {
        const value = entry.value === null ? '' : entry.value;
        this.extras.push({
          key: {value: entry.key, errors: []},
          value: {value: value, errors: []},
          type: {value: entry.type, errors: []}
        });
      });
    },
    newTemplate() {
      // Not perfect, but avoids the HTML input validation error.
      this.name = ' ';
      this.extras = [];
      this.currentTemplate = null;
      this.resetState = !this.resetState;
    },
  },
  computed: {
    paginatedTemplates: function() {
      return kadi.paginateList(this.filteredTemplates, this.page, this.perPage);
    },
    isDirty: function() {
      for (let i = 0; i < this.extras.length; i++) {
        const extra = this.extras[i];
        if (extra.key.value.trim() !== '' || extra.value.value.trim() !== '') {
          return true;
        }
      }
      return false;
    }
  },
  mounted: function() {
    $.ajax(kadi.js_resources.get_metadata_templates_endpoint)
    .done(data => {
      this.templates = data;
      this.initialized = true;

      if (this.extras.length === 0) {
        this.resetState = !this.resetState;
      }
    }).fail(xhr => kadi.alerts.alert('Error loading templates.', {xhr: xhr, type: 'danger'}));
  }
});
