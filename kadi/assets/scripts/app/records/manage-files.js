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

/* global dropzone */
new Vue({
  components: {
    FileDropzone,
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
      active: 4,
    },
  },
  methods: {
    getUploadUrl(dropzoneFiles) {
      return dropzoneFiles[0].file.uploadEndpoint;
    },

    addedFile(dropzoneFile) {
      const file = {
        id: kadi.utils.randomAlnum(), // For use in v-for as long as the file has no proper ID.
        name: dropzoneFile.name,
        size: dropzoneFile.size,
        chunkCount: dropzoneFile.upload.totalChunkCount,
        mimetype: '',
        viewEndpoint: null,
        uploadEndpoint: null,
        finishEndpoint: null,
        progress: 0,
        oldName: null,
        oldMimetype: null,
        checked: false,
        editing: false,
        state: this.states.pending,
        dropzoneFile,
      };

      // Dropzone cannot deal with empty files otherwise.
      if (dropzoneFile.upload.totalChunkCount === 0) {
        file.chunkCount = dropzoneFile.upload.totalChunkCount = 1;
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

        addedFiles.forEach((file) => {
          this.files.push(file);
          this.queuedFiles.push(file);
        });
        this.processNextFile();
      }, 100);
    },

    uploadProgress(dropzoneFile, progress) {
      if (progress === 100) {
        return;
      }
      dropzoneFile.file.progress = progress;
    },

    error(dropzoneFile, response, xhr) {
      if (xhr && xhr.status !== 0) {
        this.cancelUploads(dropzoneFile.file, true);
        if (xhr.status === 413) {
          kadi.alert(response.description, {type: 'info', scrollTo: false});
        } else {
          kadi.alert(response.description, {xhr, scrollTo: false});
        }
      }
    },

    chunksUploaded(dropzoneFile, done) {
      const file = dropzoneFile.file;
      file.progress = 100;
      file.state = this.states.processing;

      this.queuedFiles.shift();
      done();
      this.processNextFile();

      $.ajax({
        url: file.finishEndpoint,
        method: 'POST',
      })
        .done(() => this.updateStatus(file))
        .fail((xhr) => {
          this.cancelUploads(file, true);
          if (xhr.status === 413) {
            kadi.alert(xhr.responseJSON.description, {type: 'info', scrollTo: false});
          } else {
            kadi.alert(xhr.responseJSON.description, {xhr, scrollTo: false});
          }
        });
    },

    cancelUploads(files, force = false) {
      this.prevIndex = -1;

      const _cancel = (file) => {
        dropzone.dropzone.cancelUpload(file.dropzoneFile);
        kadi.utils.removeFromList(this.queuedFiles, file);
        kadi.utils.removeFromList(this.files, file);
      };

      const _files = kadi.utils.asList(files).slice();
      _files.forEach((file) => {
        if (!force && [this.states.uploading, this.states.processing].includes(file.state)) {
          // Do not cancel if the file is close to being finished.
          const chunks = file.dropzoneFile.upload.chunks;
          if (chunks && chunks.length < file.chunkCount) {
            _cancel(file);
          }
        } else {
          _cancel(file);
        }
      });
      this.processNextFile();
    },

    updateStatus(file) {
      let interval = 1000;

      const _updateStatus = () => {
        $.ajax({
          url: file.statusEndpoint,
          data: {_internal: true},
        })
          .done((data) => {
            if (data.status === 'active') {
              file.state = this.states.active;
              file.viewEndpoint = data.file._links.view;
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
          .fail((xhr) => kadi.alert(xhr.responseJSON.description, {xhr, scrollTo: false}));
      };

      _updateStatus();
    },

    updateFiles(newFiles) {
      const files = this.files.slice();
      const _newFiles = kadi.utils.asList(newFiles);

      _newFiles.forEach((newFile) => {
        let toUpdate = null;
        for (const file of files) {
          if (file.id === newFile.id) {
            toUpdate = file;
            break;
          }
        }

        if (toUpdate !== null) {
          toUpdate.name = newFile.name;
          toUpdate.mimetype = newFile.mimetype;
        }
      });
    },

    processNextFile() {
      if (this.queuedFiles.length > 0 && this.queuedFiles[0].state !== this.states.uploading) {
        const file = this.queuedFiles[0];
        file.state = this.states.uploading;

        $.ajax({
          url: kadi.js_resources.new_file_endpoint,
          method: 'POST',
          data: JSON.stringify(file, ['name', 'size']),
        })
          .done((data) => {
            file.id = data.file.id;
            file.uploadEndpoint = data.upload.upload;
            file.finishEndpoint = data.upload.finish;
            file.statusEndpoint = data.upload.status;
            dropzone.dropzone.processFile(file.dropzoneFile);
          })
          .fail((xhr) => {
            this.cancelUploads(file, true);
            if (xhr.status === 413) {
              kadi.alert(xhr.responseJSON.description, {type: 'info', scrollTo: false});
            } else {
              kadi.alert(xhr.responseJSON.description, {xhr, scrollTo: false});
            }
          });
      }
    },

    deleteFiles(files) {
      this.prevIndex = -1;
      this.requestInProgress = true;

      $.ajax({
        url: kadi.js_resources.delete_files_endpoint,
        method: 'POST',
        data: JSON.stringify(kadi.utils.asList(files), ['id']),
      })
        .done((data) => {
          const _files = this.files.slice();
          data.forEach((file) => {
            let toRemove = null;
            for (const f of _files) {
              if (f.id === file.id) {
                toRemove = f;
                break;
              }
            }

            if (toRemove !== null) {
              kadi.utils.removeFromList(this.files, toRemove);
            }
          });
        })
        .fail((xhr) => kadi.alert(xhr.responseJSON.description, {xhr}))
        .always(() => this.requestInProgress = false);
    },

    editFile(file) {
      file.editing = !file.editing;

      if (file.editing) {
        file.oldName = file.name;
        file.oldMimetype = file.mimetype;
      } else {
        if (file.name !== file.oldName || file.mimetype !== file.oldMimetype) {
          $.ajax({
            url: kadi.js_resources.edit_files_endpoint,
            method: 'POST',
            data: JSON.stringify([file], ['id', 'name', 'mimetype']),
          })
            .done((data) => this.updateFiles(data))
            .fail((xhr) => {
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

    editFiles(files) {
      const _files = kadi.utils.asList(files).slice();

      this.editingGlobal = !this.editingGlobal;
      if (this.editingGlobal) {
        _files.forEach((file) => file.editing = false);
      } else {
        const filename = this.globalFilename.trim();
        const mimetype = this.globalMimetype.trim();

        this.globalFilename = '';
        this.globalMimetype = '';

        if (filename !== '' || mimetype !== '') {
          let basename = filename;
          let extension = '';
          if (filename !== '') {
            const extIndex = filename.lastIndexOf('.');
            if (extIndex !== -1) {
              basename = filename.substring(0, extIndex);
              extension = filename.substring(extIndex);
            }
          }

          let index = 1;
          const newFiles = [];

          _files.forEach((file) => {
            const newFile = {id: file.id};
            if (filename !== '') {
              newFile.name = `${basename}_${index++}${extension}`;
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
            data: JSON.stringify(newFiles),
          })
            .done((data) => this.updateFiles(data))
            .fail((xhr) => {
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

    checkFile(file, e) {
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
    /* eslint-disable no-param-reassign */
    activeFilesCount() {
      return this.files.slice().reduce((acc, file) => (file.state === this.states.active ? acc += 1 : acc), 0);
    },
    processingFilesCount() {
      return this.files.slice().reduce((acc, file) => (file.state === this.states.processing ? acc += 1 : acc), 0);
    },
    editingFilesCount() {
      return this.files.slice().reduce((acc, file) => (file.editing ? acc += 1 : acc), 0);
    },
    currentActiveFilesCount() {
      return this.filteredFiles.slice().reduce((acc, file) => (file.state === this.states.active ? acc += 1 : acc), 0);
    },
    /* eslint-enable no-param-reassign */
    currentFilesize() {
      return this.filteredFiles.slice()
        .reduce((acc, file) => (file.state === this.states.active ? acc + file.size : acc), 0);
    },
    currentCheckedFiles() {
      return this.filteredFiles.slice().filter((file) => file.checked);
    },
    paginatedFiles() {
      return kadi.utils.paginateList(this.filteredFiles, this.page, this.perPage);
    },
    isProcessing() {
      return this.queuedFiles.length > 0 || this.processingFilesCount > 0;
    },
    allFilesChecked: {
      get() {
        return this.currentCheckedFiles.length === this.currentActiveFilesCount;
      },
      set(isChecked) {
        const files = this.filteredFiles.slice();
        this.prevIndex = -1;

        if (isChecked) {
          files.forEach((file) => {
            if (file.state === this.states.active) {
              file.checked = true;
            }
          });
        } else {
          files.forEach((file) => file.checked = false);
        }
      },
    },
  },
  mounted() {
    $.ajax(kadi.js_resources.get_files_endpoint)
      .done((data) => {
        data.forEach((file) => {
          file.viewEndpoint = file._links.view;
          file.oldName = null;
          file.oldMimetype = null;
          file.editing = false;
          file.checked = false;
          file.state = this.states.active;
        });

        this.files = data;
        this.initialized = true;
      })
      .fail((xhr) => kadi.alert('Error loading files.', {xhr}));

    /* eslint-disable consistent-return */
    window.addEventListener('beforeunload', (e) => {
      if (this.isProcessing) {
        e.preventDefault();
        (e || window.event).returnValue = '';
        return '';
      }
    });
    /* eslint-enable consistent-return */
  },
});
