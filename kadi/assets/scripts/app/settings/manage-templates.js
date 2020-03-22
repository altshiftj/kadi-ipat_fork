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
    extras: kadi.js_resources.extras,
    currentTemplate: kadi.js_resources.current_template,
    submitCurrentTemplate: false,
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
      $.ajax(template._links.self)
      .done(data => {
        this.currentTemplate = template.id;
        this.submitCurrentTemplate = true;
        this.$refs.name.input = data.name;

        this.$refs.extras.removeExtras();
        this.$refs.extras.addExtras(data.data);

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
      this.currentTemplate = null;
      this.submitCurrentTemplate = false;
      // Avoids showing the validation error in the HTML since the field is required.
      this.$refs.name.input = ' ';

      this.$refs.extras.removeExtras();
      for (let i = 0; i < 3; i++) {
        this.$refs.extras.addExtra();
      }
    },

    saveAsCopy: function() {
      this.submitCurrentTemplate = false;
      this.$nextTick(() => $(this.$refs.form.$el).trigger('submit'));
    }
  },
  mounted: function() {
    const numExtras = this.extras.values.length;
    if (numExtras === 0) {
      for (let i = numExtras; i < 3; i++) {
        this.$refs.extras.addExtra();
      }
    } else {
      this.$refs.extras.addExtras(this.extras.values, this.extras.is_formdata);
    }

    this.$refs.pagination.updateData();
  }
});
