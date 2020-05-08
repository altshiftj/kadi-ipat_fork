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

import FileDropzone from 'scripts/lib/components/FileDropzone.vue';

new Vue({
  components: {
    FileDropzone
  },
  el: '#vm',
  data: {
    files: [],
    filteredFiles: [],
    addedFiles: [],
    queuedFiles: [],
    globalFilename: '',
    globalMimetype: '',
    editingGlobal: false,
    requestInProgress: false,
    addedFileTimeoutHandle: null,
    page: 1,
    perPage: 10,
    prevIndex: -1,
    initialized: false,
    states: {
      pending: 1,
      uploading: 2,
      processing: 3,
      active: 4
    }
  },
  methods: {
    getUploadUrl: function(dropzoneFiles) {
      return dropzoneFiles[0].file.upload_endpoint;
    },

    addedFile: function(dropzoneFile) {
      let file = {
        id: null,
        name: dropzoneFile.name,
        size: dropzoneFile.size,
        chunk_count: dropzoneFile.upload.totalChunkCount,
        mimetype: '',
        view_endpoint: null,
        upload_endpoint: null,
        finish_endpoint: null,
        progress: 0,
        oldName: null,
        oldMimetype: null,
        checked: false,
        editing: false,
        state: this.states.pending,
        dropzoneFile: dropzoneFile
      };

      // Dropzone cannot really handle empty files.
      if (dropzoneFile.upload.totalChunkCount === 0) {
        dropzoneFile.upload.totalChunkCount = 1;
        file.chunk_count = 1;
      }

      dropzoneFile.file = file;
      this.addedFiles.push(file);

      if (this.addedFileTimeoutHandle !== null) {
        clearTimeout(this.addedFileTimeoutHandle);
      }

      // Buffer added files so Vue can handle large amounts of files better.
      this.addedFileTimeoutHandle = setTimeout(() => {
        const addedFiles = this.addedFiles.slice();
        this.addedFiles = [];

        addedFiles.forEach(file => {
          this.files.push(file);
          this.queuedFiles.push(file);
        });
        this.processNextFile();
      }, 100);
    },

    uploadProgress: function(dropzoneFile, progress) {
      if (progress === 100) return;
      dropzoneFile.file.progress = progress;
    },

    error: function(dropzoneFile, response, xhr) {
      if (xhr && xhr.status !== 0) {
        this.cancelUploads(dropzoneFile.file, true);
        if (xhr.status === 413) {
          kadi.alert(response.description, {type: 'info', scrollTo: false});
        } else {
          kadi.alert(response.description, {xhr: xhr, scrollTo: false});
        }
      }
    },

    chunksUploaded: function(dropzoneFile, done) {
      const file = dropzoneFile.file;
      file.progress = 100;
      file.state = this.states.processing;

      this.queuedFiles.shift();
      done();
      this.processNextFile();

      $.ajax({
        url: file.finish_endpoint,
        method: 'POST'
      })
      .done(data => this.updateStatus(file))
      .fail(xhr => {
        this.cancelUploads(file, true);
        if (xhr.status === 413) {
          kadi.alert(xhr.responseJSON.description, {type: 'info', scrollTo: false});
        } else {
          kadi.alert(xhr.responseJSON.description, {xhr: xhr, scrollTo: false});
        }
      });
    },

    cancelUploads: function(files, force=false) {
      this.prevIndex = -1;

      const _cancel = file => {
        dropzone.dropzone.cancelUpload(file.dropzoneFile);
        kadi.utils.removeFromList(this.queuedFiles, file);
        kadi.utils.removeFromList(this.files, file);
      };

      files = kadi.utils.asList(files).slice();
      files.forEach(file => {
        if (!force && [this.states.uploading, this.states.processing].includes(file.state)) {
          // Do not cancel if the file is close to being finished.
          const chunks = file.dropzoneFile.upload.chunks;
          if (chunks && chunks.length < file.chunk_count) {
            _cancel(file);
          }
        } else {
          _cancel(file);
        }
      });
      this.processNextFile();
    },

    updateStatus: function(file) {
      let interval = 1000;

      const _updateStatus = () => {
        $.ajax({
          url: file.status_endpoint,
          data: {_internal: true}
        }).done(data => {
          if (data.status === 'active') {
            file.state = this.states.active;
            file.view_endpoint = data.file._links.view;
            this.updateFiles(data.file);
          } else if (data.status === 'inactive') {
            this.cancelUploads(file, true);
            kadi.alert(data.error, {scrollTo: false});
          } else {
            if (interval < 30000) {
              interval += 1000;
            }
            setTimeout(_updateStatus, interval);
          }
        })
        .fail(xhr => kadi.alert(xhr.responseJSON.description, {xhr: xhr, scrollTo: false}));
      };

      _updateStatus();
    },

    updateFiles: function(newFiles) {
      const files = this.files.slice();
      newFiles = kadi.utils.asList(newFiles);

      newFiles.forEach(newFile => {
        const greppedFiles = $.grep(files, f => f.id === newFile.id);
        if (greppedFiles.length === 1) {
          const file = greppedFiles[0];
          file.name = newFile.name;
          file.mimetype = newFile.mimetype;
        }
      });
    },

    processNextFile: function() {
      if (this.queuedFiles.length > 0 && this.queuedFiles[0].state !== this.states.uploading) {
        const file = this.queuedFiles[0];
        file.state = this.states.uploading;

        $.ajax({
          url: kadi.js_resources.new_file_endpoint,
          method: 'POST',
          data: JSON.stringify(file, ['name', 'size'])
        })
        .done(data => {
          file.id = data.file.id;
          file.upload_endpoint = data.upload.upload;
          file.finish_endpoint = data.upload.finish;
          file.status_endpoint = data.upload.status;
          dropzone.dropzone.processFile(file.dropzoneFile);
        })
        .fail(xhr => {
          this.cancelUploads(file, true);
          if (xhr.status === 413) {
            kadi.alert(xhr.responseJSON.description, {type: 'info', scrollTo: false});
          } else {
            kadi.alert(xhr.responseJSON.description, {xhr: xhr, scrollTo: false});
          }
        });
      }
    },

    deleteFiles: function(files) {
      this.prevIndex = -1;
      this.requestInProgress = true;

      files = kadi.utils.asList(files).slice();

      $.ajax({
        url: kadi.js_resources.delete_files_endpoint,
        method: 'POST',
        data: JSON.stringify(files, ['id'])
      })
      .done(data => {
        files = this.files.slice();
        data.forEach(file => {
          const _files = $.grep(files, function(f) {
            return f.id === file.id;
          });

          if (_files.length === 1) {
            kadi.utils.removeFromList(this.files, _files[0]);
          }
        });
      })
      .fail(xhr => kadi.alert(xhr.responseJSON.description, {xhr}))
      .always(() => this.requestInProgress = false);
    },

    editFile: function(file) {
      file.editing = !file.editing;

      if (file.editing) {
        file.oldName = file.name;
        file.oldMimetype = file.mimetype;
      } else {
        if (file.name !== file.oldName || file.mimetype !== file.oldMimetype) {
          $.ajax({
            url: kadi.js_resources.edit_files_endpoint,
            method: 'POST',
            data: JSON.stringify([file], ['id', 'name', 'mimetype'])
          })
          .done(data => this.updateFiles(data))
          .fail(xhr => {
            if (xhr.status === 400) {
              kadi.alert('Invalid name and/or MIME type.');
            } else {
              kadi.alert(xhr.responseJSON.description, {xhr});
            }
            file.name = file.oldName;
            file.mimetype = file.oldMimetype;
          });
        }
      }
    },

    editFiles: function(files) {
      files = kadi.utils.asList(files).slice();

      this.editingGlobal = !this.editingGlobal
      if (this.editingGlobal) {
        files.forEach(file => file.editing = false);
      } else {
        const filename = this.globalFilename.trim();
        const mimetype = this.globalMimetype.trim();

        this.globalFilename = '';
        this.globalMimetype = '';

        if (filename !== '' || mimetype  !== '') {
          let basename = filename;
          let extension = '';
          if (filename != '') {
            const extIndex = filename.lastIndexOf('.');
            if (extIndex !== -1) {
              basename = filename.substring(0, extIndex);
              extension = filename.substring(extIndex);
            }
          }

          let index = 1;
          const newFiles = [];

          files.forEach(file => {
            const newFile = {
              id: file.id
            }
            if (filename !== '') {
              newFile.name = `${basename} (${index++})${extension}`;
            }
            if (mimetype !== '') {
              newFile.mimetype = mimetype;
            }
            newFiles.push(newFile);
          });

          this.requestInProgress = true;
          $.ajax({
            url: kadi.js_resources.edit_files_endpoint,
            method: 'POST',
            data: JSON.stringify(newFiles)
          })
          .done(data => this.updateFiles(data))
          .fail(xhr => {
            if (xhr.status === 400) {
              kadi.alert('Invalid name and/or MIME type.');
            } else {
              kadi.alert(xhr.responseJSON.description, {xhr});
            }
          })
          .always(() => this.requestInProgress = false);
        }
      }
    },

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
  },
  computed: {
    activeFilesCount: function() {
      return this.files.slice().reduce((acc, file) => file.state === this.states.active ? acc += 1 : acc, 0);
    },
    processingFilesCount: function() {
      return this.files.slice().reduce((acc, file) => file.state === this.states.processing ? acc += 1 : acc, 0);
    },
    editingFilesCount: function() {
      return this.files.slice().reduce((acc, file) => file.editing ? acc += 1 : acc, 0);
    },
    currentActiveFilesCount: function() {
      return this.filteredFiles.slice().reduce((acc, file) => file.state === this.states.active ? acc += 1 : acc, 0);
    },
    currentFilesize: function() {
      return this.filteredFiles.slice()
             .reduce((acc, file) => file.state === this.states.active ? acc + file.size : acc, 0);
    },
    currentCheckedFiles: function() {
      return this.filteredFiles.slice().filter(file => file.checked);
    },
    paginatedFiles: function() {
      return kadi.utils.paginateList(this.filteredFiles, this.page, this.perPage);
    },
    isProcessing: function() {
      return this.queuedFiles.length > 0 || this.processingFilesCount > 0;
    },
    allFilesChecked: {
      get: function() {
        return this.currentCheckedFiles.length === this.currentActiveFilesCount;
      },
      set: function(isChecked) {
        const files = this.filteredFiles.slice();
        this.prevIndex = -1;

        if (isChecked) {
          files.forEach(file => {
            if (file.state === this.states.active) {
              file.checked = true;
            }
          });
        } else {
          files.forEach(file => file.checked = false);
        }
      }
    }
  },
  mounted: function() {
    $.ajax(kadi.js_resources.get_files_endpoint)
    .done((data) => {
      data.forEach(file => {
        file.view_endpoint = file._links.view;
        file.oldName = null;
        file.oldMimetype = null;
        file.editing = false;
        file.checked = false;
        file.state = this.states.active;
      });

      this.files = data;
      this.initialized = true;
    })
    .fail(xhr => kadi.alert('Error loading files.', {xhr}));

    window.addEventListener('beforeunload', e => {
      if (this.isProcessing) {
        e.preventDefault();
        (e || window.event).returnValue = '';
        return '';
      }
    });
  }
});
