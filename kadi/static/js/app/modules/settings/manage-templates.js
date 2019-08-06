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
    resetState() {
      this.extras = [];
      for (let i = 0; i < 3; i++) {
        this.addField();
      }
    },
    loadTemplate(template) {
      this.currentTemplate = template.id;

      $.ajax(template._links.self)
      .done(data => {
        this.name = data.name;
        this.extras = [];
        data.data.forEach(entry => {
          this.addField(entry.key, entry.value === null ? '' : entry.value, entry.type);
        });
      })
      .fail(xhr => kadi.alerts.alert('Error loading template.', {xhr: xhr, type: 'danger'}));
    },
    removeTemplate(template) {
      $.ajax({
        url: template._actions.remove,
        method: 'DELETE',
      })
      .done(() => kadi.removeFromList(template, this.templates))
      .fail(xhr => kadi.alerts.alert('Error removing template.', {xhr: xhr, type: 'danger'}));
    },
    newTemplate() {
      this.name = ' ';
      this.currentTemplate = null;
      this.resetState();
    },
  },
  computed: {
    paginatedTemplates: function() {
      return kadi.paginateList(this.filteredTemplates, this.page, this.perPage);
    }
  },
  mounted: function() {
    $.ajax(kadi.js_resources.get_metadata_templates_endpoint)
    .done(data => {
      this.templates = data;
      this.initialized = true;

      if (this.extras.length === 0) {
        this.resetState();
      }
    }).fail(xhr => kadi.alerts.alert('Error loading templates.', {xhr: xhr, type: 'danger'}));
  }
});
