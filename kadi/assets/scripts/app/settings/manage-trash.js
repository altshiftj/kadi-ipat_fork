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
    resources: [],
    total: 0,
    perPage: 10,
    initialized: false
  },
  methods: {
    updateData: function(data) {
      this.initialized = true;
      this.resources = data.items;
      this.total = data._pagination.total_items;
    },
    restoreResource: function(resource) {
      if (!confirm(`Are you sure you want to restore '${resource.title}'?`)) {
        return;
      }

      this.$set(resource, 'disabled', true);
      $.ajax({url: resource._links.restore, method: 'POST'})
      .done(() => {
        this.$refs.pagination.updateData();
        kadi.alert('Resource restored successfully.', {type: 'success'});
      })
      .fail(xhr => {
        kadi.alert('Error restoring resource.', {xhr});
        resource.disabled = false;
      });
    },
    purgeResource: function(resource) {
      if (!confirm(`Are you sure you want to permanently delete '${resource.title}'?`)) {
        return;
      }

      this.$set(resource, 'disabled', true);
      $.ajax({url: resource._links.purge, method: 'POST'})
      .done(() => {
        this.$refs.pagination.updateData();
        kadi.alert('Resource deleted successfully.', {type: 'success'});
      })
      .fail(xhr => {
        kadi.alert('Error deleting resource.', {xhr});
        resource.disabled = false;
      });
    }
  }
});
