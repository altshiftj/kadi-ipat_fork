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
    files: [],
    filteredFiles: [],
    page: 1,
    perPage: 10,
    prevIndex: -1,
    requestInProgress: false,
    initialized: false
  },
  methods: {
    checkFile: function(file, e) {
      const files = this.filteredFiles.slice();
      const currentIndex = files.indexOf(file);

      if (e.shiftKey && this.prevIndex >= 0) {
        const start = Math.min(currentIndex, this.prevIndex);
        const end = Math.max(currentIndex, this.prevIndex);

        for (let i = start; i <= end; i++) {
          if (i < files.length) {
            files[i].checked = e.target.checked;
          }
        }
      }
      this.prevIndex = currentIndex;
    },
    downloadFiles: function(files) {
      this.requestInProgress = true;
      $.ajax({
        url: kadi.js_resources.download_files_endpoint,
        method: 'POST',
        data: JSON.stringify(files, ['id'])
      })
      .done(() => kadi.getNotifications())
      .fail(xhr => {
        if (xhr.status === 429) {
          kadi.alert(xhr.responseJSON.description, {type: 'info'});
        } else {
          kadi.alert(xhr.responseJSON.description, {xhr});
        }
      })
      .always(() => this.requestInProgress = false);
    },
    templateFromExtras: function(extras) {
      let extraTemplate = [];

      for (const extra of extras) {
        let extraTemplateEntry = {type: extra.type};

        if (extra.key) extraTemplateEntry.key = extra.key;
        if (extra.unit) extraTemplateEntry.unit = extra.unit;

        if (['dict', 'list'].includes(extra.type)) {
          extraTemplateEntry.value = this.templateFromExtras(extra.value);
        }

        extraTemplate.push(extraTemplateEntry);
      }

      return extraTemplate;
    },
    exportExtras: function() {
      this.requestInProgress = true;
      const extras = this.templateFromExtras(kadi.js_resources.extras);
      const identifier = kadi.js_resources.identifier;

      $.ajax({
        url: kadi.js_resources.new_template_endpoint,
        method: 'POST',
        data: JSON.stringify({name: identifier, type: 'extras', data: extras})
      })
      .done(() => kadi.alert(`Template '${identifier}' created successfully.`, {type: 'success'}))
      .fail(xhr => kadi.alert('Error creating template.', {xhr}))
      .always(() => this.requestInProgress = false);
    }
  },
  computed: {
    totalFilesize: function() {
      return this.filteredFiles.slice().reduce((acc, file) => acc + file.size, 0);
    },
    totalFileCounter: function() {
      const length = this.filteredFiles.length;
      return length === 1 ? length + ' File' : length + ' Files';
    },
    paginatedFiles: function() {
      return kadi.utils.paginateList(this.filteredFiles, this.page, this.perPage);
    },
    checkedFiles: function() {
      return this.filteredFiles.slice().filter(file => file.checked);
    },
    allFilesChecked: {
      get: function() {
        return this.checkedFiles.length === this.filteredFiles.length;
      },
      set: function(isChecked) {
        const files = this.filteredFiles.slice();
        this.prevIndex = -1;

        if (isChecked) {
          files.forEach(file => file.checked = true);
        } else {
          files.forEach(file => file.checked = false);
        }
      }
    }
  },
  mounted: function() {
    $.ajax(kadi.js_resources.get_files_endpoint)
    .done(data => {
      data.forEach(file => file.checked = false);
      this.files = data;
      this.initialized = true;
    })
    .fail(xhr => kadi.alert('Error loading files.', {xhr}));
  }
});
