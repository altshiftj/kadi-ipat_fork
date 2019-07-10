var vm = new Vue({
  el: '#vm',
  data: {
    files: [],
    filteredFiles: [],
    uploadingFiles: [],
    queuedFiles: [],
    globalFilename: '',
    globalMimetype: '',
    editingGlobal: false,
    requestInProgress: false,
    page: 1,
    perPage: 10,
    prevIndex: -1,
    addedFileTimeoutHandle: null,
    initialized: false
  },
  methods: {
    addFile: function(uploadFile) {
      this.queuedFiles.push(uploadFile);
      if (this.addedFileTimeoutHandle !== null) {
        clearTimeout(this.addedFileTimeoutHandle);
      }

      this.addedFileTimeoutHandle = setTimeout(() => {
        const queuedFiles = this.queuedFiles.slice();
        this.queuedFiles = [];

        queuedFiles.forEach(uploadFile => {
          let file = {
            id: uploadFile.upload.uuid,
            name: uploadFile.name,
            size: uploadFile.size,
            mimetype: '',
            editing: false,
            checked: false,
            progress: 0,
            url: null
          };
          uploadFile._file = file;
          file._uploadFile = uploadFile;
          if (kadi.js_resources.max_filesize !== null && uploadFile.size > kadi.js_resources.max_filesize) {
            notificationAlertsVm.alert(
              `'${uploadFile.name}' exceeds the maximum size (${kadi.filesizeFormat(kadi.js_resources.max_filesize)})`,
              {type: 'danger'}
            );
          } else {
            this.files.push(file);
            this.uploadingFiles.push(file);
            this.processNextFile();
          }
        });
      }, 100);
    },
    uploadProgress: function(file, progress) {
      if (progress === 100) return;
      file._file.progress = progress;
    },
    error: function(file) {
      if (typeof file.xhr !== 'undefined') {
        const status = file.xhr.status;
        if (status !== 0) {
          if (status === 413) {
            notificationAlertsVm.alert('Maximum file size exceeded for this Record', {type: 'danger'});
          } else {
            notificationAlertsVm.alert(`Error uploading '${file.name}'`, {xhr: file.xhr, type: 'danger'});
          }
          this.cancelUploads([file._file]);
        }
      }
    },
    chunksUploaded: function(file, done) {
      const _nextFile = () => {
        done();
        this.uploadingFiles.shift();
        this.processNextFile();
      }

      $.ajax({
        url: `${kadi.js_resources.base_url}/${file._file.id}/finish`,
        method: 'POST',
      }).done(data => {
        this.updateFiles([data.file]);
        file._file.progress = 100;
        file._file.url = `${kadi.js_resources.base_url}/${file._file.id}`;
        _nextFile();
      }).fail(xhr => {
        notificationAlertsVm.alert(`Error saving '${file.name}'`, {xhr:xhr, type: 'danger'});
        this.deleteFiles([file._file]);
        _nextFile();
      });
    },
    processNextFile: function() {
      if (this.uploadingFiles.length > 0 && dropzone.dropzone.getUploadingFiles().length === 0) {
        dropzone.dropzone.processFile(this.uploadingFiles[0]._uploadFile);
      }
    },
    deleteFiles: function(files) {
      files = files.slice();
      this.prevIndex = -1;
      this.requestInProgress = true;

      $.ajax({
        url: kadi.js_resources.base_url + '/delete',
        method: 'POST',
        data: JSON.stringify(files, ['id'])
      }).done(() => {
        files.forEach(file => kadi.removeFromList(file, this.files));
        this.requestInProgress = false;
      }).fail(xhr => {
        const status = xhr.status;
        if (files.length > 1) {
          notificationAlertsVm.alert('Error deleting files', {xhr: xhr, type: 'danger'});
        } else {
          notificationAlertsVm.alert(`Error deleting '${files[0].name}'`, {xhr: xhr, type: 'danger'});
        }
        this.requestInProgress = false;
      });
    },
    cancelUploads: function(files) {
      files = files.slice();
      files.forEach(file => {
        dropzone.dropzone.cancelUpload(file._uploadFile);
        kadi.removeFromList(file, this.uploadingFiles);
      });

      this.deleteFiles(files);
      this.processNextFile();
    },
    checkFile: function(file, event) {
      const files = this.filteredFiles.slice();
      const currentIndex = files.indexOf(file);

      if (event.shiftKey && this.prevIndex >= 0) {
        const start = Math.min(currentIndex, this.prevIndex);
        const end = Math.max(currentIndex, this.prevIndex);

        for (let i = start; i <= end; i++) {
          if (i < files.length) {
            files[i].checked = event.target.checked;
          }
        }
      }
      this.prevIndex = currentIndex;
    },
    updateFiles: function(newFiles) {
      const files = this.files.slice();
      newFiles.forEach(function(newFile) {
        const _files = $.grep(files, function(f) {
          return f.id === newFile.id;
        });
        if (_files.length === 1) {
          file = _files[0];
          file.name = newFile.name;
          file.mimetype = newFile.mimetype;
          file.size = newFile.size;
        }
      });
    },
    editFile: function(file) {
      file.editing = !file.editing;
      if (!file.editing) {
        $.ajax({
          url: kadi.js_resources.base_url,
          method: 'PATCH',
          data: JSON.stringify([file], ['id', 'name', 'mimetype'])
        })
        .done(data => this.updateFiles(data.files))
        .fail(xhr => notificationAlertsVm.alert(`Error editing '${file.name}'`, {xhr: xhr, type: 'danger'}));
      }
    },
    editFiles: function(files) {
      files = files.slice();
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
            const dotIndex = filename.lastIndexOf('.');
            if (dotIndex !== -1) {
              basename = filename.substr(0, dotIndex);
              extension = filename.substr(dotIndex, filename.length);
            }
          }

          let index = 1;
          files.forEach(file => {
            if (filename !== '') {
              file.name = `${basename} (${index++})${extension}`;
            }
            if (mimetype !== '') {
              file.mimetype = mimetype;
            }
          });

          this.requestInProgress = true;
          $.ajax({
            url: kadi.js_resources.base_url,
            method: 'PATCH',
            data: JSON.stringify(files, ['id', 'name', 'mimetype'])
          }).done(data => this.updateFiles(data.files))
          .fail(xhr => notificationAlertsVm.alert('Error editing files', {xhr: xhr, type: 'danger'}))
          .always(() => this.requestInProgress = false);
        }
      }
    }
  },
  computed: {
    paginatedFiles: function() {
      return kadi.paginateList(this.filteredFiles, this.page, this.perPage);
    },
    checkedFiles: function() {
      return this.filteredFiles.slice().filter(file => file.checked);
    },
    editingFiles: function() {
      return this.filteredFiles.slice().filter(file => file.editing);
    },
    totalFilesize: function() {
      return this.filteredFiles.slice().reduce((acc, file) => file.progress === 100 ? acc + file.size : acc, 0);
    },
    totalFileCount: function() {
      var count = this.uploadedFilteredFileCount;
      return count === 1 ? count + ' File' : count + ' Files';
    },
    uploadedFilteredFileCount: function() {
      return this.filteredFiles.slice().reduce((acc, file) => file.progress === 100 ? acc += 1 : acc, 0);
    },
    uploadedFileCount: function() {
      return this.files.length - this.uploadingFiles.length;
    },
    isDirty: function() {
      return this.uploadingFiles.length > 0;
    },
    allFilesChecked: {
      get: function() {
        return this.checkedFiles.length === this.uploadedFilteredFileCount;
      },
      set: function(isChecked) {
        const files = this.filteredFiles.slice();
        this.prevIndex = -1;

        if (isChecked) {
          files.forEach(file => {
            if (file.progress === 100) {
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
        file.checked = false;
        file.editing = false;
        file.progress = 100;
        file.url = file._links.view;
      });
      this.files = data;
      this.initialized = true;
    }).fail(xhr => notificationAlertsVm.alert('Error loading Files', {xhr: xhr, type: 'danger'}));
  }
});
