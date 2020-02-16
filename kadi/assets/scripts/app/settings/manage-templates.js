/* Copyright 2020 Karlsruhe Institute of Technology
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *     http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License. */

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
      .fail(xhr => kadi.alert('Error loading template.', {xhr}));
    },

    removeTemplate: function(template) {
      if (!confirm(`Are you sure you want to remove '${template.name}'?`)) {
        return;
      }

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
        kadi.alert('Error removing template.', {xhr});
        template.disabled = false;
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
