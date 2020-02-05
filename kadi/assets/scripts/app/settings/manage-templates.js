new Vue({
  el: '#vm',
  data: {
    name: kadi.js_resources.name,
    extras: kadi.js_resources.extras,
    currentTemplate: null,
    minFields: 3,
    templates: [],
    total: 0,
    perPage: 10,
    initialized: false
  },
  methods: {
    updateData: function(data) {
      this.initialized = true;
      this.templates = data.items;
      this.total = data._pagination.total_items;
    },

    loadTemplate: function(template) {
      this.currentTemplate = template.id;

      $.ajax(template._links.self)
      .done(data => {
        this.name = data.name;
        this.extras = [];
        data.data.forEach(item => this.$refs.extraFields.addField(item.key, item.value, item.unit, item.type));
        this.$nextTick(() => this.$refs.form.$el.scrollIntoView(true));
      })
      .fail(xhr => kadi.alerts.alert('Error loading template.', {xhr: xhr}));
    },

    removeTemplate: function(template) {
      kadi.utils.confirm(`Are you sure you want to remove '${template.name}'?`, () => {
        this.$set(template, 'disabled', true);
        $.ajax({
          url: template._actions.remove,
          method: 'DELETE'
        })
        .done(() => {
          this.$refs.pagination.updateData();
          if (template.id === this.currentTemplate) {
            this.newTemplate();
          }
        })
        .fail(xhr => {
          kadi.alerts.alert('Error removing template.', {xhr: xhr});
          template.disabled = false;
        });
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
    this.currentTemplate = kadi.js_resources.current_template;
    if (this.currentTemplate === null) {
      for (let i = this.extras.length; i < this.minFields; i++) {
        this.$refs.extraFields.addField();
      }
    }

    this.$refs.pagination.updateData();
  }
});
