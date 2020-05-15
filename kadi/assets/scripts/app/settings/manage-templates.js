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
    currentTemplate: kadi.js_resources.current_template,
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
        this.$refs.name.input = data.name;
        this.$refs.editor.initializeEditor(data.data);
        this.$refs.form.clean();

        this.$nextTick(() => kadi.utils.scrollIntoView(this.$refs.name.$el, 'top'));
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
          this.discardChanges();
        }
        kadi.alert('Template removed successfully.', {type: 'success'});
      })
      .fail(xhr => {
        kadi.alert('Error removing template.', {xhr});
        template.disabled = false;
      });
    },
    discardChanges: function() {
      this.currentTemplate = null;
      // Avoids showing the validation error in the HTML since the field is required (the name gets stripped anyway).
      this.$refs.name.input = ' ';
      this.$refs.editor.initializeEditor();
      this.$refs.form.clean();
    }
  },
  computed: {
    formAction: function() {
      return this.currentTemplate !== null ? `?current_template=${this.currentTemplate}` : '';
    }
  },
  mounted: function() {
    const extras = kadi.js_resources.extras;
    if (extras.length > 0) {
      this.$refs.editor.initializeEditor(extras);
    }
  }
});
